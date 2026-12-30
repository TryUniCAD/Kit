# Install the repository environment

## Purpose

Prepare an isolated Kit checkout for Python integration work.
This procedure uses the repository lockfile.
It does not install a CAD application or run tests.

## Before you start

- Install Git and `uv`.
- Obtain read access to the [Kit repository](https://github.com/TryUniCAD/Kit).
- Select an unused checkout directory.
- Provide network access for the locked dependencies.
- Read [the contribution workflow](../Reference/Overview/Contributing.md) before making changes.

Kit requires Python 3.11 or later in its package metadata.
Use Python 3.14 for the sample conversion, Fusion native inspection and CLI research.
The first-use environment excludes development groups and optional development dependencies.
Contributors should install the tooling required by their task separately.
See [dependency selection](https://docs.astral.sh/uv/concepts/projects/sync/) for the `uv` group and extra rules.

## Procedure

Copy each command as one line. Keep both hyphens in options such as `--no-default-groups`.

1. Clone into an unused directory with `git clone https://github.com/TryUniCAD/Kit.git Kit`.
2. Open the checkout with `cd Kit`.
3. Fetch the current main branch with `git fetch origin main`. Stop if the fetch fails.
4. Run `git rev-parse origin/main FETCH_HEAD`. Check that the two commit identifiers match.
5. Choose an unused directory and a unique branch name for the task.
   For example, run `git worktree add ../KitIntegration -b feat/integration origin/main`.
6. Open that worktree with `cd ../KitIntegration`.
7. Install the locked environment with `uv sync --frozen --no-default-groups --python 3.14`.
8. Record the revision with `git rev-parse HEAD`. Verify that it matches step 4.
9. Check the version with `uv run --frozen --no-default-groups kit --version`.
10. List formats with `uv run --frozen --no-default-groups kit formats`.
11. Check the SDK import with `uv run --frozen --no-default-groups python -c "from convert import convert"`.

The CLI prints its version and format catalogue. The import succeeds without output.
The recorded revision identifies the installed source.

## Verify the installation with Kit JSON

Use the [first-use example](../Examples/FirstUse.py) to check a saved length without a CAD file.
Start at the worktree root. Choose an unused directory for the two output files.
If `FirstUse` already exists, choose another name before running these commands.

1. Create the directory with `mkdir FirstUse`.
2. Open it with `cd FirstUse`.
3. Run `uv run --frozen --no-default-groups python ../Documentation/Examples/FirstUse.py`.
4. Inspect the result with `uv run --frozen --no-default-groups kit decode Width.json -o Inspection.json`.
5. Return to the root with `cd ..`.

The script prints the output path and byte count. It reopens `Width.json` and prints `Width 25.0 mm`.
In `FirstUse/Inspection.json`, find `Width` under `document`. Check the value `25.0` and unit `mm`.
Keep `Width.json` as the interchange document. The inspection report wraps that document with decode information.
If the values differ, stop and retain both files with the recorded revision.

For other saved scripts, run `uv run --frozen --no-default-groups python path/to/script.py` from the worktree root.

## Package identity

The distribution name is `unicad-kit`.
The public SDK packages are `convert` and `interchange`.
Use `from convert import convert` for the public conversion function.
Do not infer an import name from the distribution name.

The separate console-script declaration installs the `kit` executable from `KitCli`.
Keep `--no-default-groups` on subsequent repository commands to avoid installing development groups automatically.
For contributor tooling, follow the task's declared group and extra requirements.
The locked scanner dependencies include the [filelock security override](../Changes/Ci/Dependencies/FilelockSecurityUpgrade.md).
Windows native research supervision also requires the locked `dev` extra.
See [research prerequisites](ResearchCommandLine.md).
The `kit` plugin entry-point group continues to expose the SDK function.
Run `uv run --frozen --no-default-groups kit --help` for available commands.
See [the CLI procedure](CommandLine.md) for conversion and developer decoding.

## If the task fails

- **Repository access fails.** Check the account and repository URL. Stop until you can access the correct repository.
- **The worktree or branch exists.** Choose another name. Preserve the existing checkout and branch.
- **A dependency fails to install.** Record the locked dependency and platform error. Keep the lockfile unchanged.
- **Python cannot import the SDK.** Use `uv run --frozen --no-default-groups python`. Avoid the unrelated package named `kit`.

## Remove the task environment

Keep the source files and outputs until the task owner no longer needs them.
Remove only the environment or worktree that belongs to this task.
Do not remove shared checkouts or CAD source files during cleanup.

## Related information

- [Package metadata](../../pyproject.toml)
- [Getting started](../GettingStarted.md)
- [Select a format](SelectFormat.md)
