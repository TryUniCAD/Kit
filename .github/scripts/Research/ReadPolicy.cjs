async function ReadPolicy(
  Github,
  Context,
  BaseSha,
  FileName = ".github/DecodingResearch.json",
) {
  let Policy;
  try {
    const Response = await Github.rest.repos.getContent({
      ...Context.repo,
      path: FileName,
      ref: BaseSha,
    });
    Policy = JSON.parse(
      Buffer.from(Response.data.content, "base64").toString("utf8"),
    );
  } catch (Failure) {
    if (Failure.status === 404) return null;
    throw Failure;
  }
  if (
    Policy.Version !== 1 ||
    !Array.isArray(Policy.Prefixes) ||
    !Array.isArray(Policy.Files) ||
    !Array.isArray(Policy.CompanionFiles) ||
    ![Policy.CompanionPrefixes ?? [], Policy.DeniedPrefixes ?? []].every(
      (Prefixes) =>
        Array.isArray(Prefixes) &&
        Prefixes.every(
          (PathName) => typeof PathName === "string" && PathName.endsWith("/"),
        ),
    ) ||
    !Policy.Prefixes.every(
      (PathName) => typeof PathName === "string" && PathName.endsWith("/"),
    ) ||
    !Policy.Files.every((PathName) => typeof PathName === "string") ||
    !Policy.CompanionFiles.every((PathName) => typeof PathName === "string")
  )
    throw new Error("Invalid decoding research policy");
  return Policy;
}

module.exports = { ReadPolicy };
