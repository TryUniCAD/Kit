import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from Classify import classify_items
from Fetch import fetch_project
from Render import render_bar


def main():
    parser = argparse.ArgumentParser(description="Generate project backed README feature progress images")
    parser.add_argument("--snapshot", type=Path, help="Use an exported project snapshot and label images as previews")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[4]
    config = json.loads((root / "Documentation/Planning/ReadmeProgress.json").read_text(encoding="utf-8"))
    brand = config["BrandColor"]
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", brand):
        raise ValueError("BrandColor must be a six digit hexadecimal colour")
    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8")) if args.snapshot else fetch_project(config["ProjectId"])
    formats = classify_items(snapshot)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    outputs = {}
    detail = ["# Kit feature progress", "", "Updated " + timestamp, "", "Source: " + snapshot["Project"], "",
              "Complete means implemented but awaiting full verification. Verified requires explicit feature-level qualification and revision-pinned evidence.", "",
              "Counts cover tracked project feature scopes, not every vendor version or universal conversion support.", ""]
    for area, rows in formats.items():
        outputs[("Solidworks" if area == "SOLIDWORKS" else area) + ".svg"] = render_bar(area, rows, brand, timestamp, bool(args.snapshot))
        detail.extend(["## " + area, ""])
        for state in ("Not completed", "Complete", "Verified"):
            selected = [row for row in rows if row["State"] == state]
            detail.extend([f"### {state} ({len(selected)})", ""])
            for row in selected:
                title = row["Name"].replace("\n", " ").replace("<", "&lt;").replace(">", "&gt;")
                detail.append(f"- {title}" + (f' — [evidence]({row["Evidence"]})' if state == "Verified" else ""))
            detail.append("")
    outputs["Features.md"] = "\n".join(detail)
    outputs["Progress.json"] = json.dumps({"Updated": timestamp, "Project": snapshot["Project"], "Preview": bool(args.snapshot), "Formats": formats}, indent=2) + "\n"
    args.output.mkdir(parents=True, exist_ok=True)
    for name, content in outputs.items():
        (args.output / name).write_text(content, encoding="utf-8", newline="\n")
    print(json.dumps({area: {state: sum(row["State"] == state for row in rows) for state in ("Not completed", "Complete", "Verified")} for area, rows in formats.items()}))


if __name__ == "__main__":
    main()
