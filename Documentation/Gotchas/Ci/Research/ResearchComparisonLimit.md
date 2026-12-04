# Research comparison file limit

A complete commit comparison can contain more files than GitHub returns.
The compare API returns at most 300 changed files, including when commits are paginated.
Treating that list as complete could conceal a production change in a research candidate.

The decoding research selector requires fewer than 300 files and an exact ancestor base.
At the limit, use full queue acceptance rather than infer eligibility.
Both rename paths must be allowed.
The classifier and aggregate read the policy from the trusted candidate base.
See [the queue change](../../../Changes/Ci/DecodingResearchQueue.md) and [GitHub's comparison contract](https://docs.github.com/en/rest/commits/commits#compare-two-commits).
