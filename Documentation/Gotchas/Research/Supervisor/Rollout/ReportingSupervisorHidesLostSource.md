# A reporting supervisor does not prove that its source exists

A running supervisor has loaded its modules and continues to report after its reader checkout is deleted. The intake then fails with `reader checkout changed`, but the gap worker reports `waiting`, not `held`. Recovery saw recent reports and returned `healthy`.

Check the files of each checkout before you accept a running supervisor. Set `GIT_OPTIONAL_LOCKS=0` for this check, because `git status` otherwise writes the index of a checkout that is in use.
