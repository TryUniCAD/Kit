# Review instructions

Follow [AGENTS.md](AGENTS.md) and the canonical
[repository skill](.agents/skills/standard-pr-practice/SKILL.md).
The [reviewer registry](.agents/skills/standard-pr-practice/ReviewBot.json)
is the sole source of reviewer identities and trigger commands.

Opening any PR starts one automatic review. Check its current revision and pending requests before posting a mention.
The author or a repository collaborator can request reassessment with one complete
`AccountReview.MentionCommands` entry as a new PR comment.
Reopening, pushing, editing or marking ready does not start another review.
Exclude merge privileges and policy choices about who may authorize merges from findings, scores and approval.
Continue to report implementation defects that bypass enforced checks.
Never invoke a removed reviewer or its slash commands.

Review the bounded delivery across all changed paths, including `Documentation/` and `re/`.
The diff-size classification is not a source-review exclusion.
Respect the research code-style exemption without exempting correctness or acceptance claims.
Attach findings to applicable native diff lines.
P1 and P2 defects block approval; P3 suggestions remain advisory.
Incomplete coverage remains explicit and prevents approval.
