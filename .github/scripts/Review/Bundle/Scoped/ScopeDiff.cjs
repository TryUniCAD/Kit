const { execFileSync } = require("node:child_process");
const { ScopeEntry } = require("./ScopeEntry.cjs");

function ScopeDiff(request, inputs) {
  if (
    !Number.isSafeInteger(request.Settings.ReviewBudgetCents) ||
    request.Settings.ReviewBudgetCents < 1 ||
    request.Settings.ReviewBudgetCents > 10000
  )
    throw Error("Invalid scoped review allowance");
  const limit = Math.min(
    60000,
    Math.max(4000, request.Settings.ReviewBudgetCents * 300),
  );
  const ranked = request.FileList.map((file) => ({
    ...file,
    risk: [file.filename, file.previous_filename || ""].some((name) =>
      /auth|secret|token|security|permission|migration|workflow|\.github\//i.test(
        name,
      ),
    )
      ? 5
      : /\.(py|js|cjs|mjs|jsx|ts|tsx|c|cc|cpp|h|hpp|cs|java|kt|rs|go|swift|sh|ps1)$/i.test(
            file.filename,
          )
        ? 4
        : /evidence|receipt|verification|measur|acceptance/i.test(file.filename)
          ? 3
          : file.filename.startsWith("Documentation/Planning/Generated/")
            ? 0
            : 1,
  })).sort(
    (left, right) =>
      right.risk - left.risk || left.filename.localeCompare(right.filename),
  );
  const selected = [];
  const unavailable = [];
  let used = 0;
  for (const file of ranked) {
    if (used >= limit) break;
    if (
      Object.hasOwn(request.GeneratedProof?.files || {}, file.filename) ||
      inputs.files.some((input) => input.path === file.filename)
    )
      continue;
    const patch = ReadPatch(request, file);
    if (patch === null) {
      unavailable.push(file.filename);
      continue;
    }
    const entry = ScopeEntry(
      file,
      patch,
      Math.min(limit - used, Math.max(8000, Math.floor(limit / 2))),
      limit - used,
    );
    if (entry) {
      selected.push(entry);
      used += Buffer.byteLength(JSON.stringify(entry));
    }
  }
  return {
    mode: "adaptive-diff",
    limit_bytes: limit,
    selected_bytes: used,
    changed_files: request.FileList.length,
    selected_files: selected.length,
    outside_scope_files: request.FileList.length - selected.length,
    unavailable_diffs: unavailable,
    files: selected,
  };
}

function ReadPatch(request, file) {
  try {
    return execFileSync(
      "git",
      [
        "--literal-pathspecs",
        "--no-pager",
        "diff",
        "--no-ext-diff",
        "--no-textconv",
        "--no-color",
        "--unified=3",
        request.Evidence.merge_base_sha,
        request.Evidence.head_sha,
        "--",
        file.filename,
        ...(file.previous_filename ? [file.previous_filename] : []),
      ],
      { maxBuffer: 134217728, timeout: 30000 },
    );
  } catch (error) {
    if (error.code === "ENOBUFS") return null;
    throw error;
  }
}

module.exports = { ScopeDiff };
