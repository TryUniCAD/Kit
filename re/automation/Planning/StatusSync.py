import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from Planning.Lease import project_lock
from Planning.Status.Api import credential, graphql
from Planning.Status.Category import category
from Planning.Status.Remote import metadata, read_rows, scan, write_rows


def deliveries(rows, token):
    numbers = {scope: int(scope[2:]) for scope in rows if scope.startswith("PR") and scope[2:].isdigit()}
    result = {}
    for start in range(0, len(numbers), 30):
        batch = list(numbers.items())[start:start + 30]
        query = 'query{repository(owner:"TryUniCAD",name:"Kit"){' + " ".join(f'p{number}:pullRequest(number:{number}){{state}}' for _, number in batch) + '}}'
        values = graphql(query, {}, token)["repository"]
        for scope, number in batch:
            if values.get(f"p{number}"):
                result[scope] = {"OPEN": ("open", "Open PR"), "MERGED": ("complete", "Merged PR"), "CLOSED": ("cancelled", "Closed PR")}[values[f"p{number}"]["state"]]
    return result


def migrate(root, audit, apply=False, token=None, resume=False):
    project = json.loads((root / "Documentation/Planning/Project.json").read_text(encoding="utf-8"))["id"]
    board = json.loads((root / "Documentation/Planning/Generated/BoardData.json").read_text(encoding="utf-8"))
    sources = {row["Id"]: row for row in board["Items"]}
    with project_lock(project):
        fields = metadata(project, token, provision=apply)
        snapshot_path = audit.with_suffix(".snapshot.json")
        if resume:
            saved_snapshot = json.loads(snapshot_path.read_bytes())
            if saved_snapshot["Project"] != project:
                raise ValueError("Migration snapshot belongs to another project")
            rows = saved_snapshot["Items"]
        else:
            rows = scan(project, token)
            snapshot_path.write_text(json.dumps({"Project": project, "Items": rows}), encoding="utf-8")
        live_deliveries = deliveries(rows, token)
        report = {"Project": project, "Applied": apply, "Changes": [], "PreservedDone": [], "Conflicts": []}
        work = []
        for scope, row in rows.items():
            values = row["fields"]
            current = values.get("Status")
            if current == "Done":
                report["PreservedDone"].append(scope)
                continue
            if values.get("Decoder state"):
                continue
            source = sources.get(scope, {})
            recorded = values.get("Recorded status") or source.get("Status", "")
            kind = values.get("Scope type") or source.get("Kind", "")
            if scope in live_deliveries:
                recorded, kind = live_deliveries[scope]
            target = category(recorded, kind, scope, historical=True)
            if current not in {None, "Planned", "Todo", "In Progress", target}:
                continue
            if current != target:
                work.append((scope, row, target))
        for start in range(0, len(work), 50):
            batch = work[start:start + 50]
            fresh = read_rows([row["id"] for _, row, _ in batch], token) if apply else {row["id"]: row for _, row, _ in batch}
            updates = []
            for scope, row, target in batch:
                if fresh[row["id"]]["fields"].get("Status") == target:
                    rows[scope] = fresh[row["id"]]
                    continue
                if fresh[row["id"]]["updated"] != row["updated"]:
                    report["Conflicts"].append(scope)
                    continue
                report["Changes"].append({"Scope": scope, "Before": row["fields"].get("Status"), "After": target})
                updates.append((row["id"], {"Status": target}))
                if scope in live_deliveries:
                    updates[-1][1].update({"Recorded status": live_deliveries[scope][0], "Scope type": live_deliveries[scope][1]})
            if apply:
                saved = write_rows(project, fields, updates, token)
                for scope, row, _ in batch:
                    if row["id"] in saved:
                        if saved[row["id"]]["content"] != row["content"]:
                            raise ValueError("Project ownership changed during migration")
                        rows[scope] = saved[row["id"]]
            audit.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            print(f"Reconciled {min(start + 50, len(work))}/{len(work)} cards", flush=True)
        audit.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        if apply:
            cache = Path.home() / ".cache/Kit/Projects" / project
            cache.mkdir(parents=True, exist_ok=True)
            (cache / "Index.json").write_text(json.dumps({"Project": project, "Items": rows}), encoding="utf-8")
        return {"Changes": len(report["Changes"]), "Categories": dict(Counter(row["After"] for row in report["Changes"])), "PreservedDone": len(report["PreservedDone"]), "Conflicts": report["Conflicts"]}


def main():
    parser = argparse.ArgumentParser(description="Split historical project statuses without changing ownership or completed cards")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--token-file", type=Path)
    parser.add_argument("--resume", action="store_true", help="Recheck and continue the existing external migration snapshot")
    parser.add_argument("--run", type=Path, help="Retry the latest observation of an existing decoder run instead of migrating cards")
    args = parser.parse_args()
    root = args.root.resolve()
    audit = args.audit.resolve()
    if audit.is_relative_to(root):
        parser.error("store the transient migration audit outside the checkout")
    if args.run:
        from Planning.Status.Observe import ProjectObserver
        import os
        if args.token_file:
            os.environ["KIT_PROJECT_TOKEN_FILE"] = str(args.token_file.resolve())
        observer = ProjectObserver(args.run.resolve(), root)
        value = observer.record()
        if value is None:
            parser.error("no prepared decoder plan is present")
        if args.apply:
            observer.publish(value)
        audit.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"Scopes": len(value["Scopes"]), "Applied": args.apply}))
    else:
        print(json.dumps(migrate(root, audit, args.apply, credential(args.token_file), args.resume)))


if __name__ == "__main__":
    main()
