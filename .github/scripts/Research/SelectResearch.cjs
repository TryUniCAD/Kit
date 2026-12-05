const { IsDecodeScope } = require("./IsDecodeScope.cjs");
const { ReadPolicy } = require("./ReadPolicy.cjs");

async function IsResearch(Github, Context) {
  if (Context.eventName !== "merge_group") return false;
  const Group = Context.payload.merge_group;
  if (
    !/^[0-9a-f]{40}$/.test(Group?.base_sha ?? "") ||
    !/^[0-9a-f]{40}$/.test(Group?.head_sha ?? "") ||
    Group.head_sha !== Context.sha
  )
    return false;
  const Policy = await ReadPolicy(Github, Context, Group.base_sha);
  if (!Policy) return false;
  const Comparison = (
    await Github.rest.repos.compareCommits({
      ...Context.repo,
      base: Group.base_sha,
      head: Group.head_sha,
      per_page: 1,
    })
  ).data;
  if (
    Comparison.status !== "ahead" ||
    Comparison.merge_base_commit?.sha !== Group.base_sha ||
    !Comparison.files?.length ||
    Comparison.files.length >= 300 ||
    !Comparison.files.every((FileInfo) => typeof FileInfo.patch === "string")
  )
    return false;
  return IsDecodeScope(Comparison.files, Policy);
}

module.exports = { IsResearch };
