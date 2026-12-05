const { IsResearchPr } = require("./SelectPrResearch.cjs");

async function CheckPrCodeql(Github, Context, MergeSha) {
  if (!/^[0-9a-f]{40}$/.test(MergeSha ?? ""))
    throw new Error("CodeQL requires a verified current PR merge revision");
  const TrustedSha = (
    await Github.rest.repos.getCommit({
      ...Context.repo,
      ref: Context.payload.repository.default_branch,
    })
  ).data.sha;
  if (!/^[0-9a-f]{40}$/.test(TrustedSha ?? ""))
    throw new Error("Invalid trusted CodeQL policy revision");
  const [Trusted, Proposed] = await Promise.all(
    [TrustedSha, MergeSha].map((Ref) =>
      Github.rest.repos.getContent({
        ...Context.repo,
        path: ".github/workflows/CodeqlPullRequest.yml",
        ref: Ref,
      }),
    ),
  );
  if (!Trusted.data.sha || Trusted.data.sha !== Proposed.data.sha)
    throw new Error(
      "CodeQL enforcement graph differs from accepted default-branch policy; trusted rollout is required",
    );
  return IsResearchPr(
    Github,
    { ...Context, repo: Context.repo, eventName: "pull_request" },
    TrustedSha,
  );
}

module.exports = { CheckPrCodeql };
