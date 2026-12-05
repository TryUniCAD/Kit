function IsDecodeScope(ChangedFiles, Policy) {
  if (!ChangedFiles.every((FileInfo) => typeof FileInfo.patch === "string"))
    return false;
  const Paths = ChangedFiles.flatMap((FileInfo) => [
    FileInfo.filename,
    ...(FileInfo.previous_filename ? [FileInfo.previous_filename] : []),
  ]);
  if (
    !Paths.every(
      (PathName) =>
        typeof PathName === "string" &&
        !PathName.split("/").some((Segment) =>
          ["", ".", ".."].includes(Segment),
        ) &&
        !/(write|encod|generat)/i.test(
          PathName.replace("Documentation/Planning/Generated/", ""),
        ) &&
        (Policy.Files.includes(PathName) ||
          Policy.CompanionFiles.includes(PathName) ||
          Policy.Prefixes.some((Prefix) => PathName.startsWith(Prefix))),
    )
  )
    return false;
  return ChangedFiles.some(
    (FileInfo) =>
      Policy.Files.includes(FileInfo.filename) ||
      Policy.Prefixes.some((Prefix) => FileInfo.filename.startsWith(Prefix)),
  );
}

module.exports = { IsDecodeScope };
