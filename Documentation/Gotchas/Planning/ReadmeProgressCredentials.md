# README progress needs a project credential

## Expectation

The repository Actions token can read the organization's project because it can read and write repository contents.

## Actual behavior

Repository content access does not provide organization project access.
GitHub's [Projects automation guide](https://docs.github.com/en/issues/planning-and-tracking-with-projects/automating-your-project/automating-projects-using-actions) requires an appropriate project credential.
The README workflow needs the separate `PROGRESS_PROJECT_TOKEN` secret.
No repository Actions secrets existed during the initial implementation inspection.

## Workaround

Supply a credential with project read access through the repository Actions secret store.
Keep its permissions separate from the repository token used to publish generated progress data.
Failed refreshes retain the previous image and its original timestamp; they never publish zero progress as a fallback.
See [configuration and status rules](../../Planning/ReadmeProgress.md).
