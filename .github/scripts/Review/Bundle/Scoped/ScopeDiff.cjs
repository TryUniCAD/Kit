const { execFileSync } = require("node:child_process");
const { ScopeEntry } = require("./ScopeEntry.cjs");
const { SourcePath } = require("./ScopeMaterial.cjs");

function RiskLevel(file) {
  for (const name of [file.filename, file.previous_filename || ""]) {
    if (/^\.github\/(workflows|actions|scripts)\//i.test(name)) return 5;
    if (/\.(md|rst|txt)$/i.test(name)) continue;
    if (
      /auth(?!or(?:s|ship)?(?:[./_-]|$))|credential|secret|password|token(?!iz)|security|permission|privilege|migration|workflow|sign[-_]?in|login/i.test(
        name,
      )
    )
      return 5;
  }
  if ([file.filename, file.previous_filename].some(SourcePath)) return 4;
  if (/evidence|receipt|verification|measur|acceptance/i.test(file.filename))
    return 3;
  return file.filename.startsWith("Documentation/Planning/Generated/") ? 0 : 1;
}

function ScopeDiff(request, inputs) {
  if (
    !Number.isSafeInteger(request.Settings.ReviewBudgetCents) ||
    request.Settings.ReviewBudgetCents < 1 ||
    request.Settings.ReviewBudgetCents > 10000
  )
    throw Error("Invalid scoped review allowance");
  const textLimit = Math.min(
    60000,
    Math.max(4000, request.Settings.ReviewBudgetCents * 300),
  );
  const ranked = request.FileList.map((file) => ({
    ...file,
    risk: RiskLevel(file),
  })).sort(
    (left, right) =>
      right.risk - left.risk || left.filename.localeCompare(right.filename),
  );
  const supplied = new Set(inputs.files.map((input) => input.path));
  const candidates = ranked.filter(
    (file) =>
      !Object.hasOwn(request.GeneratedProof?.files || {}, file.filename) &&
      !supplied.has(file.filename),
  );
  const selected = [];
  const unavailable = [];
  let used = 0;
  let textUsed = 0;
  const sources = candidates.filter((file) => file.risk >= 4).length;
  const limit = sources
    ? Math.min(
        120000,
        Math.max(textLimit, request.Settings.ReviewBudgetCents * 1000),
      )
    : textLimit;
  for (const [index, file] of candidates.entries()) {
    const source = file.risk >= 4;
    const remaining = source
      ? limit - used
      : Math.min(limit - used, textLimit - textUsed);
    if (remaining < 128) break;
    const reserve = source
      ? Math.min(Math.max(0, remaining - 1024), (sources - index - 1) * 2048)
      : 0;
    const patch = ReadPatch(request, file);
    if (patch === null) {
      unavailable.push(file.filename);
      continue;
    }
    const entry = ScopeEntry(
      file,
      patch,
      Math.max(8000, Math.floor((source ? limit : textLimit) / 2)),
      remaining - reserve,
    );
    if (entry) {
      selected.push(entry);
      const size = Buffer.byteLength(JSON.stringify(entry));
      used += size;
      if (!source) textUsed += size;
    }
  }
  return {
    mode: "adaptive-diff",
    high_risk:
      ranked.some((file) => file.risk === 5) ||
      selected.some(
        (entry) =>
          entry.risk === 4 &&
          /^[+-](?![+-]).*(?:authenticat|authoriz|permission|privilege|credential|password|access[_-]?token|bearer |api[_-]?key)/im.test(
            entry.patch,
          ),
      ),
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
