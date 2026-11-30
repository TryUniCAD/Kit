const { execFileSync } = require("node:child_process");

function ScopeEntry(file, patch, allowance, remaining, request) {
  let end = Math.min(patch.length, allowance);
  while (end && end < patch.length && (patch[end] & 0xc0) === 0x80) end--;
  if (end < patch.length) end = Math.max(0, patch.lastIndexOf(10, end - 1) + 1);
  const entry = {
    path: file.filename,
    status: file.status,
    risk: file.risk,
    patch: "",
    patch_bytes: patch.length,
    assessed_bytes: end,
    truncated: end < patch.length,
  };
  if ((request.GeneratedProof?.reviewed_inputs || []).includes(file.filename)) {
    const fullInput = Object.fromEntries(
      [
        [
          "before",
          request.Evidence.merge_base_sha,
          file.previous_filename || file.filename,
          file.status === "added",
        ],
        [
          "after",
          request.Evidence.head_sha,
          file.filename,
          file.status === "removed",
        ],
      ].map(([phase, revision, name, absent]) => [
        phase,
        absent
          ? null
          : new TextDecoder("utf-8", { fatal: true }).decode(
              execFileSync("git", ["show", `${revision}:${name}`], {
                maxBuffer: 134217728,
                timeout: 30000,
              }),
            ),
      ]),
    );
    if (Buffer.byteLength(JSON.stringify(fullInput)) + 1000 < allowance)
      entry.full_input = fullInput;
  }
  while (true) {
    entry.patch = new TextDecoder("utf-8", { fatal: true }).decode(
      patch.subarray(0, end),
    );
    entry.assessed_bytes = end;
    entry.truncated = end < patch.length;
    if (!end || Buffer.byteLength(JSON.stringify(entry)) <= remaining) break;
    end = Math.max(0, patch.lastIndexOf(10, Math.floor(end * 0.75) - 1) + 1);
  }
  if (!end || !/^@@[^\n]*\n[\s\S]*?(?:^\+(?!\+)|^-(?!--))/m.test(entry.patch))
    return null;
  return entry;
}

module.exports = { ScopeEntry };
