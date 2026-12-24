# Merge policy can distort a code review

The reviewer should assess a proposal without deciding who can authorize a merge.
On [PR 611](https://github.com/TryUniCAD/Kit/pull/611#pullrequestreview-6500901522), the author successfully requested review.
The model treated proposed merge roles in a guide as a blocking defect under the trusted agent rules.
The same author had already received [approval on an earlier revision](https://github.com/TryUniCAD/Kit/pull/611#pullrequestreview-6499736041).

Keep operator instructions about merge authority outside both review prompts' scoring criteria.
Keep concrete defects in scope, including code that bypasses an enforced check.
After protected deployment, request a new assessment for an affected open PR.
An earlier report remains attached to its original revision.
