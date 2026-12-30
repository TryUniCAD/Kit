from Planning.Status.Api import graphql
from Planning.Status.Category import OPTIONS


FIELDS = '''id fullDatabaseId updatedAt content{... on DraftIssue{id assignees(first:100){nodes{id login}}}} fieldValues(first:100){nodes{... on ProjectV2ItemFieldTextValue{text field{... on ProjectV2Field{name}}} ... on ProjectV2ItemFieldSingleSelectValue{name optionId field{... on ProjectV2SingleSelectField{name}}}}}'''


def metadata(project, token=None, provision=False):
    rows = graphql('query($p:ID!){node(id:$p){... on ProjectV2{fields(first:100){nodes{... on ProjectV2Field{id name} ... on ProjectV2SingleSelectField{id name options{id name color description}}}}}}}', {"p": project}, token)["node"]["fields"]["nodes"]
    fields = {row["name"]: row for row in rows if "name" in row}
    if provision:
        status = fields["Status"]
        options = [dict(row) for row in status["options"]]
        renamed = False
        if not any(row["name"] == "Planned" for row in options):
            for row in options:
                if row["name"] == "Todo":
                    row.update(name="Planned", color=OPTIONS["Planned"][0], description=OPTIONS["Planned"][1])
                    renamed = True
        known = {row["name"] for row in options}
        options.extend({"name": name, "color": color, "description": description} for name, (color, description) in OPTIONS.items() if name not in known)
        if renamed or len(options) != len(status["options"]):
            fields["Status"] = graphql('mutation($f:ID!,$o:[ProjectV2SingleSelectFieldOptionInput!]!){updateProjectV2Field(input:{fieldId:$f,singleSelectOptions:$o}){projectV2Field{... on ProjectV2SingleSelectField{id name options{id name color description}}}}}', {"f": status["id"], "o": options}, token)["updateProjectV2Field"]["projectV2Field"]
        for name in ("Decoder state", "Decoder evidence"):
            if name not in fields:
                fields[name] = graphql('mutation($p:ID!,$n:String!){createProjectV2Field(input:{projectId:$p,name:$n,dataType:TEXT}){projectV2Field{... on ProjectV2Field{id name}}}}', {"p": project, "n": name}, token)["createProjectV2Field"]["projectV2Field"]
    return fields


def parse(row):
    values = {value["field"]["name"]: value.get("text", value.get("name")) for value in row["fieldValues"]["nodes"] if value}
    return {"id": row["id"], "updated": row["updatedAt"], "fields": values, "content": row.get("content")}


def scan(project, token=None, cancelled=lambda: False):
    cursor, result = None, {}
    while True:
        if cancelled():
            raise InterruptedError("Project scan deferred until the next run")
        page = graphql('query($p:ID!,$c:String){node(id:$p){... on ProjectV2{items(first:100,after:$c){nodes{' + FIELDS + '} pageInfo{hasNextPage endCursor}}}}}', {"p": project, "c": cursor}, token)["node"]["items"]
        for node in page["nodes"]:
            row = parse(node)
            identity = row["fields"].get("Scope ID") or "unmapped:" + row["id"]
            if identity:
                if identity in result:
                    raise ValueError("Duplicate project scope: " + identity)
                result[identity] = row
        if not page["pageInfo"]["hasNextPage"]:
            return result
        cursor = page["pageInfo"]["endCursor"]


def read_rows(identities, token=None):
    nodes = graphql('query($i:[ID!]!){nodes(ids:$i){... on ProjectV2Item{' + FIELDS + '}}}', {"i": identities}, token)["nodes"]
    if any(row is None for row in nodes):
        raise ValueError("Project item disappeared during synchronization")
    return {row["id"]: parse(row) for row in nodes}


def write_rows(project, fields, updates, token=None):
    if sum(len(values) for _, values in updates) > 40:
        saved, batch, size = {}, [], 0
        for row in updates:
            if size + len(row[1]) > 40:
                saved.update(write_rows(project, fields, batch, token))
                batch, size = [], 0
            batch.append(row)
            size += len(row[1])
        saved.update(write_rows(project, fields, batch, token))
        return saved
    declarations, mutations, variables = ["$p:ID!"], [], {"p": project}
    options = {row["name"]: row["id"] for row in fields["Status"]["options"]}
    for index, (identity, values) in enumerate(updates):
        declarations.append(f"$i{index}:ID!")
        variables[f"i{index}"] = identity
        for offset, (name, value) in enumerate(values.items()):
            key = f"v{index}_{offset}"
            declarations.append(f"${key}:ProjectV2FieldValue!")
            variables[key] = {"singleSelectOptionId": options[value]} if name == "Status" else {"text": value}
            mutations.append(key + ':updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i' + str(index) + ',fieldId:"' + fields[name]["id"] + '",value:$' + key + '}){projectV2Item{id}}')
    if updates:
        graphql("mutation(" + ",".join(declarations) + "){" + " ".join(mutations) + "}", variables, token)
        saved = read_rows([identity for identity, _ in updates], token)
        for identity, values in updates:
            if any(saved[identity]["fields"].get(name) != value for name, value in values.items()):
                raise ValueError("Project readback differs from requested state")
        return saved
    return {}
