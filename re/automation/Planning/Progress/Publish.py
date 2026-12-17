import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


def git_command(directory, *arguments):
    return subprocess.run(["git", "-C", str(directory), *arguments], capture_output=True,
                          text=True, encoding="utf-8", timeout=90, check=False)


def require_git(directory, *arguments):
    result = git_command(directory, *arguments)
    if result.returncode:
        raise ValueError("Progress branch git operation failed: " + arguments[0])
    return result.stdout.strip()


def main():
    parser = argparse.ArgumentParser(description="Publish generated data only to the README progress branch")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--remote", help="Git destination; defaults to the configured repository")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[4]
    config = json.loads((root / "Documentation/Planning/ReadmeProgress.json").read_text(encoding="utf-8"))
    names = ("Solidworks.svg", "Fusion.svg", "Features.md", "Progress.json")
    if not all((args.input / name).is_file() for name in names):
        raise ValueError("The complete generated output is required before publication")
    if json.loads((args.input / "Progress.json").read_text(encoding="utf-8"))["Preview"]:
        raise ValueError("Preview snapshots cannot be published as live progress")
    branch = config["Branch"]
    if branch != "progress-live":
        raise ValueError("Only the dedicated progress data branch can be published")
    remote = args.remote or "https://github.com/" + config["Repository"] + ".git"
    with tempfile.TemporaryDirectory(prefix="KitReadmeProgress") as workspace:
        directory = Path(workspace)
        require_git(directory, "init", "--quiet")
        require_git(directory, "remote", "add", "origin", remote)
        require_git(directory, "config", "credential.https://github.com.helper", "!gh auth git-credential")
        probe = git_command(directory, "ls-remote", "--exit-code", "origin", "refs/heads/" + branch)
        if probe.returncode == 0:
            require_git(directory, "fetch", "--depth=1", "origin", "refs/heads/" + branch)
            require_git(directory, "checkout", "-b", branch, "FETCH_HEAD")
        elif probe.returncode == 2:
            require_git(directory, "checkout", "--orphan", branch)
        else:
            raise ValueError("Cannot inspect the progress data branch")
        for name in names:
            shutil.copyfile(args.input / name, directory / name)
        require_git(directory, "add", "--", *names)
        changed = git_command(directory, "diff", "--cached", "--quiet")
        if changed.returncode == 0:
            print("Progress data is unchanged")
            return
        if changed.returncode != 1:
            raise ValueError("Cannot inspect generated progress changes")
        require_git(directory, "-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
                    "commit", "-m", "docs: refresh live feature progress")
        require_git(directory, "push", "--no-verify", "origin", "HEAD:refs/heads/" + branch)
        print("Published progress data " + require_git(directory, "rev-parse", "HEAD"))


if __name__ == "__main__":
    main()
