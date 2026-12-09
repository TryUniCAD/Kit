import json
import subprocess


def fetch_project(project):
    query = """query($project:ID!,$cursor:String){node(id:$project){... on ProjectV2{
      url items(first:100,after:$cursor){pageInfo{hasNextPage endCursor} nodes{
        id isArchived fieldValues(first:100){pageInfo{hasNextPage} nodes{
          ... on ProjectV2ItemFieldTextValue{text field{... on ProjectV2FieldCommon{name}}}
          ... on ProjectV2ItemFieldSingleSelectValue{name field{... on ProjectV2FieldCommon{name}}}
        }} content{... on DraftIssue{title} ... on Issue{title url} ... on PullRequest{title url}}
      }}
    }}}"""
    items = []
    cursor = None
    while True:
        result = subprocess.run(
            ["gh", "api", "--hostname", "github.com", "graphql", "--input", "-"],
            input=json.dumps({"query": query, "variables": {"project": project, "cursor": cursor}}),
            text=True, encoding="utf-8", capture_output=True, timeout=90, check=False,
        )
        if result.returncode:
            raise ValueError("Project read failed; check the project read credential and GitHub availability")
        payload = json.loads(result.stdout)
        if payload.get("errors") or not payload.get("data", {}).get("node"):
            raise ValueError("Project query failed or the project is inaccessible")
        node = payload["data"]["node"]
        page = node["items"]
        for item in page["nodes"]:
            if item["fieldValues"]["pageInfo"]["hasNextPage"]:
                raise ValueError("Project item fields were truncated; refusing incomplete progress")
        items.extend(page["nodes"])
        if not page["pageInfo"]["hasNextPage"]:
            return {"Project": node["url"], "Items": items}
        following = page["pageInfo"]["endCursor"]
        if not following or following == cursor:
            raise ValueError("Project pagination did not advance")
        cursor = following
