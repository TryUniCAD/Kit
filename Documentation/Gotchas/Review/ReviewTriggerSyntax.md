# Review trigger syntax

Older instructions expected a slash command or a `Reviewers[].Comment` value for every review.
The current account reviewer uses automatic event dispatch and explicit `AccountReview.MentionCommands` instead.
Read [the registry](../../../.agents/skills/standard-pr-practice/ReviewBot.json) before submitting one complete command as a new PR comment.
The commenter needs current write, maintain, or admin permission.
Verify the responding app and reviewed head; a mention or reaction alone does not prove execution or approval.
Never fall back to a removed reviewer's slash command.
