# Review instructions

Follow [AGENTS.md](AGENTS.md) and the canonical
[repository skill](.agents/skills/standard-pr-practice/SKILL.md).
The [reviewer registry](.agents/skills/standard-pr-practice/ReviewBot.json)
is the sole source of reviewer identities and trigger commands.

PR opening, reopening, updates, and ready-for-review transitions request the configured account review automatically.
For explicit reassessment, post one complete `AccountReview.MentionCommands` entry as a new PR comment.
Never invoke a removed reviewer or its slash commands.

Review the bounded delivery across all changed paths, including `Documentation/` and `re/`.
The diff-size classification is not a source-review exclusion.
Respect the research code-style exemption without exempting correctness or acceptance claims.
Attach findings to applicable native diff lines.
P1 and P2 defects block approval; P3 suggestions remain advisory.
Incomplete coverage remains explicit and prevents approval.
