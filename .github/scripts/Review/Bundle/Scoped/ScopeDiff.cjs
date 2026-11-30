const { execFileSync } = require("node:child_process");

function ScopeDiff(request) {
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
    risk: /auth|secret|token|security|permission|migration|workflow/i.test(
      file.filename,
    )
      ? 3
      : /\.(py|js|cjs|ts|tsx|yml|yaml)$/.test(file.filename)
        ? 2
        : 1,
  })).sort(
    (left, right) =>
      right.risk - left.risk || left.filename.localeCompare(right.filename),
  );
  const selected = [];
  let used = 0;
  let remaining = request.FileList.length;
  for (const file of ranked) {
    if (used >= limit || remaining === 0) break;
    if (Object.hasOwn(request.GeneratedProof?.files || {}, file.filename)) {
      remaining--;
      continue;
    }
    const patch = execFileSync(
      "git",
      [
        "--literal-pathspecs",
        "--no-pager",
        "diff",
        "--no-ext-diff",
        "--no-textconv",
        "--no-color",
        "--unified=5",
        request.Evidence.merge_base_sha,
        request.Evidence.head_sha,
        "--",
        file.filename,
        ...(file.previous_filename ? [file.previous_filename] : []),
      ],
      { maxBuffer: 134217728, timeout: 30000 },
    );
    const allowance = Math.min(
      limit - used,
      Math.max(2000, Math.floor((limit - used) / remaining)),
    );
    let end = Math.min(patch.length, allowance);
    while (end && end < patch.length && (patch[end] & 0xc0) === 0x80) end--;
    if (end < patch.length)
      end = Math.max(0, patch.lastIndexOf(10, end - 1) + 1);
    const entry = {
      path: file.filename,
      status: file.status,
      risk: file.risk,
      patch: new TextDecoder("utf-8", { fatal: true }).decode(
        patch.subarray(0, end),
      ),
      patch_bytes: patch.length,
      assessed_bytes: end,
      truncated: end < patch.length,
    };
    let size = Buffer.byteLength(JSON.stringify(entry));
    while (end && size > limit - used) {
      end = Math.max(0, patch.lastIndexOf(10, Math.floor(end * 0.75) - 1) + 1);
      entry.patch = new TextDecoder("utf-8", { fatal: true }).decode(
        patch.subarray(0, end),
      );
      entry.assessed_bytes = end;
      entry.truncated = end < patch.length;
      size = Buffer.byteLength(JSON.stringify(entry));
    }
    if (size <= limit - used && end) {
      selected.push(entry);
      used += size;
    }
    remaining--;
  }
  return {
    mode: "adaptive-diff",
    limit_bytes: limit,
    selected_bytes: used,
    changed_files: request.FileList.length,
    selected_files: selected.length,
    outside_scope_files: request.FileList.length - selected.length,
    files: selected,
  };
}

module.exports = { ScopeDiff };
