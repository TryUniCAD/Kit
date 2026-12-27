const { IsDecodeScope } = require("./IsDecodeScope.cjs");
const { ReadPolicy } = require("./ReadPolicy.cjs");

function IsDataScope(Files, Policy) {
  return (
    IsDecodeScope(Files, Policy) &&
    Files.some((File) => File.filename.startsWith("re/")) &&
    Files.every((File) => {
      if (!["added", "modified", "removed", "renamed"].includes(File.status))
        return false;
      if ((File.status === "renamed") !== !!File.previous_filename)
        return false;
      return [File.filename, File.previous_filename].every(
        (Name) =>
          Name === undefined ||
          (!/[\\\x00-\x1f\x7f]/.test(Name) &&
            !Name.split("/").some((Part) => Part.startsWith(".")) &&
            /\.(?:jsonl?|csv|tsv|txt|md|f3d|f3z|sldprt|sldasm|slddrw|stl|step|stp|fcstd)$/i.test(
              Name,
            )),
      );
    })
  );
}

async function SelectResearch(Github, Context) {
  const Queue = Context.eventName === "merge_group";
  const Group = Context.payload.merge_group;
  const Pull = Context.payload.pull_request;
  const Base = Queue ? Group?.base_sha : Pull?.base?.sha;
  const Head = Queue ? Group?.head_sha : Pull?.head?.sha;
  if (
    (!Queue &&
      !["pull_request", "pull_request_target"].includes(Context.eventName)) ||
    !/^[0-9a-f]{40}$/.test(Base ?? "") ||
    !/^[0-9a-f]{40}$/.test(Head ?? "") ||
    (Queue && Head !== Context.sha)
  )
    return "full";
  const Policy = await ReadPolicy(Github, Context, Base);
  if (!Policy) return "full";
  const Comparison = (
    await Github.rest.repos.compareCommits({
      ...Context.repo,
      base: Base,
      head: Head,
      per_page: 1,
    })
  ).data;
  const Files = Comparison.files;
  if (
    Comparison.status !== "ahead" ||
    Comparison.merge_base_commit?.sha !== Base ||
    !Array.isArray(Files) ||
    !Files.length ||
    Files.length >= 300
  )
    return "full";
  if (IsDataScope(Files, Policy)) return "data";
  return Queue &&
    Files.every((File) => typeof File.patch === "string") &&
    IsDecodeScope(Files, Policy)
    ? "research"
    : "full";
}

module.exports = { SelectResearch, IsDataScope };
