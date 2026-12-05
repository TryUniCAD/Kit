function IsDecodeScope(ChangedFiles, Policy) {
  const Paths = ChangedFiles.flatMap((FileInfo) => [
    FileInfo.filename,
    ...(FileInfo.previous_filename ? [FileInfo.previous_filename] : []),
  ]);
  if (
    !Paths.every(
      (PathName) =>
        typeof PathName === "string" &&
        !(Policy.DeniedPrefixes ?? []).some((Prefix) =>
          PathName.startsWith(Prefix),
        ) &&
        !/(^|\/)(Emit|Pack(?!age)|Author)[^/]*\.[^/]+$/i.test(PathName) &&
        !PathName.split("/").some((Segment) =>
          ["", ".", ".."].includes(Segment),
        ) &&
        !/(write|encod|generat)/i.test(
          PathName.replace("Documentation/Planning/Generated/", ""),
        ) &&
        (Policy.Files.includes(PathName) ||
          Policy.CompanionFiles.includes(PathName) ||
          (Policy.CompanionPrefixes ?? []).some((Prefix) =>
            PathName.startsWith(Prefix),
          ) ||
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
