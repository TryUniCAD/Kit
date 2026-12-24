const { IsDataScope } = require("./SelectResearch.cjs");
const { IsDecodeScope } = require("./IsDecodeScope.cjs");
const { ReadPolicy } = require("./ReadPolicy.cjs");

async function IsResearchPr(Github, Context, PolicySha) {
  if (Context.eventName !== "pull_request") return false;
  const Pull = Context.payload.pull_request;
  const BaseSha = Pull?.base?.sha;
  const HeadSha = Pull?.head?.sha;
  if (
    !/^[0-9a-f]{40}$/.test(BaseSha ?? "") ||
    !/^[0-9a-f]{40}$/.test(HeadSha ?? "")
  )
    return false;
  const Policy = await ReadPolicy(
    Github,
    Context,
    PolicySha ?? BaseSha,
    ".github/CodeqlDecoding.json",
  );
  if (!Policy) return false;
  const Comparison = (
    await Github.rest.repos.compareCommits({
      ...Context.repo,
      base: BaseSha,
      head: HeadSha,
      per_page: 1,
    })
  ).data;
  if (
    Comparison.status !== "ahead" ||
    Comparison.merge_base_commit?.sha !== BaseSha ||
    !Comparison.files?.length ||
    Comparison.files.length >= 300
  )
    return false;
  if (IsDecodeScope(Comparison.files, Policy)) return true;
  const Research = await ReadPolicy(Github, Context, PolicySha ?? BaseSha);
  return (
    !!Research &&
    IsDataScope(Comparison.files, {
      ...Research,
      DeniedPrefixes: [
        ...(Research.DeniedPrefixes ?? []),
        ...(Policy.DeniedPrefixes ?? []),
      ],
    })
  );
}

module.exports = { IsResearchPr };
