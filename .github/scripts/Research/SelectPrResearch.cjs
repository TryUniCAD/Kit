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
  return IsDecodeScope(Comparison.files, Policy);
}

module.exports = { IsResearchPr };
