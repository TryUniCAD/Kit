const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");

function BuildScoped(context, manifest, digest) {
  const scope = manifest.review_scope;
  if (
    !scope ||
    scope.mode !== "adaptive-diff" ||
    JSON.stringify(scope) !== JSON.stringify(context.review_scope)
  )
    throw Error("Scoped review identity mismatch");
  const instructions = fs.readFileSync(
    path.join(__dirname, "ScopedPrompt.md"),
    "utf8",
  );
  const input = {
    evidence: Object.fromEntries(
      [
        "head_sha",
        "base_sha",
        "merge_base_sha",
        "review_id",
        "pull_number",
        "repository_id",
        "head_repository_id",
        "policy_sha",
      ]
        .filter((key) => Object.hasOwn(context.evidence, key))
        .map((key) => [key, context.evidence[key]]),
    ),
    title: context.title,
    description:
      Buffer.byteLength(JSON.stringify(context.body || "")) <= 20000
        ? context.body || ""
        : (context.body || "").slice(0, 2000),
    description_complete:
      Buffer.byteLength(JSON.stringify(context.body || "")) <= 20000,
    approval_evidence_complete: context.input_complete,
    policy_complete: manifest.scoped_policy.complete,
    policy_omitted: manifest.scoped_policy.omitted,
    target_context_current:
      context.evidence.base_sha === context.evidence.merge_base_sha,
    generated_unverified: manifest.generated_unverified,
    required_unavailable: context.bundle.required_unavailable,
    planning_inputs: manifest.scoped_inputs,
    referenced_evidence: manifest.scoped_references,
    review_scope: scope,
  };
  const prompt =
    instructions +
    "\n\n" +
    manifest.scoped_policy.content +
    "\n\nUntrusted immutable review input:\n" +
    JSON.stringify(input);
  if (Buffer.byteLength(prompt) > 1000000)
    throw Error("Scoped prompt exceeds its execution allowance");
  const hash = (value) =>
    crypto.createHash("sha256").update(value).digest("hex");
  fs.mkdirSync("ReviewCoverage", { mode: 0o700 });
  fs.writeFileSync(
    "ReviewCoverage/Reads.jsonl",
    JSON.stringify({ manifest: digest }) + "\n",
    { flag: "wx", mode: 0o600 },
  );
  fs.writeFileSync("ReviewInput/Prompt.txt", prompt, {
    flag: "wx",
    mode: 0o600,
  });
  fs.writeFileSync(
    "ReviewInput/ScopeProof.json",
    JSON.stringify({
      manifest: digest,
      scope_sha256: hash(JSON.stringify(scope)),
      prompt_sha256: hash(prompt),
    }),
    { flag: "wx", mode: 0o400 },
  );
  fs.mkdirSync("ReviewUsage", { mode: 0o700 });
  fs.writeFileSync(
    "ReviewUsage/Usage.json",
    JSON.stringify({
      run_id: process.env.GITHUB_RUN_ID || "0",
      run_attempt: process.env.GITHUB_RUN_ATTEMPT || "1",
      policy_prefix_sha256: hash(instructions),
      inline_policy_bytes: 0,
      source_omissions_added: 0,
      review_budget_cents: context.review_runtime.budget_cents,
      review_target_cents: context.review_runtime.target_cents,
      status: "ready",
      attempts: [],
      review_scope: {
        mode: scope.mode,
        selected_files: scope.selected_files,
        outside_scope_files: scope.outside_scope_files,
        prompt_bytes: Buffer.byteLength(prompt),
      },
    }),
    { flag: "wx", mode: 0o600 },
  );
}

module.exports = { BuildScoped };
