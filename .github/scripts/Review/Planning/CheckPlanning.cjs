const path = require("node:path");
const crypto = require("node:crypto");
const { execFileSync } = require("node:child_process");
const { BundlePath, ReadFile } = require("../Bundle/BundlePath.cjs");
const { ReadSource } = require("../Bundle/Scoped/ReadSource.cjs");
const digest = process.argv[2];
const raw = ReadFile(
  BundlePath("ReviewInput/Bundle/Manifest.json", [process.cwd()], true),
);
if (crypto.createHash("sha256").update(raw).digest("hex") !== digest)
  throw Error("Planning manifest digest mismatch");
const manifest = JSON.parse(raw);
const context = JSON.parse(
  ReadFile(BundlePath("ReviewInput/Context.json", [process.cwd()], true)),
);
if (manifest.review_scope)
  execFileSync(
    "node",
    [path.join(__dirname, "../Bundle/Scoped/CheckScope.cjs"), digest],
    { stdio: "pipe", timeout: 60000 },
  );
if (manifest.generated_unverified.length)
  throw Error("Planning reconstruction is incomplete");
const root = path.resolve("ReviewInput/Bundle");
const declared = ReadSource(
  manifest,
  root,
  manifest.policy,
  "Documentation/Planning/Generated/Manifest.json",
  160000,
);
const inventory = context.files.map(({ path, status, previous_path }) => ({
  path,
  status,
  ...(previous_path ? { previous_path } : {}),
}));
if (
  !Array.isArray(manifest.changed_files) ||
  JSON.stringify(inventory) !== JSON.stringify(manifest.changed_files)
)
  throw Error("Planning changed inventory differs from sealed manifest");
const changed = [
  ...new Set(
    manifest.changed_files.flatMap((file) => [
      file.path,
      ...(file.previous_path ? [file.previous_path] : []),
    ]),
  ),
];
if (
  declared === null &&
  changed.some((name) => name.startsWith("Documentation/Planning/"))
)
  throw Error("Trusted planning dependency inventory is unavailable");
const inputs = declared === null ? {} : JSON.parse(declared).SourceHashes;
const expected = changed.filter((name) => Object.hasOwn(inputs, name));
const outputs = changed.filter((name) =>
  name.startsWith("Documentation/Planning/Generated/"),
);
const proof = manifest.generated;
let delivered = false;
if (!expected.length && !outputs.length) {
  if (proof !== null)
    throw Error("Planning proof is outside the changed inventory");
} else {
  if (
    !proof ||
    JSON.stringify(context.generated_verification) !== JSON.stringify(proof) ||
    manifest.policy !== manifest.evidence.base_sha ||
    manifest.policy !== manifest.evidence.merge_base_sha ||
    context.evidence.base_sha !== manifest.evidence.base_sha ||
    context.evidence.head_sha !== manifest.evidence.head_sha ||
    context.evidence.merge_base_sha !== manifest.evidence.merge_base_sha ||
    context.policy_sha !== manifest.policy ||
    proof.generator_revision !== manifest.policy ||
    JSON.stringify([...proof.reviewed_inputs].sort()) !==
      JSON.stringify([...expected].sort()) ||
    outputs.some((name) => !Object.hasOwn(proof.files, name))
  )
    throw Error("Trusted planning proof identity or inputs mismatch");
  const entries = manifest.entries;
  for (const [name, phases] of Object.entries(proof.files)) {
    for (const [role, revision] of [
      ["before", manifest.evidence.merge_base_sha],
      ["after", manifest.evidence.head_sha],
    ]) {
      const entry = entries.find(
        (item) => item.path === name && item.revision === revision,
      );
      const blob = entry && manifest.blobs[entry.oid];
      if (
        !blob ||
        entry.unavailable ||
        blob.unavailable ||
        phases[role].sha256 !== blob.sha256 ||
        phases[role].bytes !== blob.bytes
      )
        throw Error(
          "Planning reconstructed output differs from immutable source",
        );
    }
  }
  const required = new Set();
  const inline = manifest.scoped_inputs;
  delivered = Boolean(
    inline?.complete && inline.files.length === expected.length,
  );
  for (const name of expected) {
    const file = context.files.find(
      (item) => item.path === name || item.previous_path === name,
    );
    if (!file || file.path !== name)
      throw Error(
        "Renamed planning input lacks qualified trusted reconstruction",
      );
    const supplied = inline?.files.find((item) => item.path === name);
    for (const [role, revision] of [
      ["before", manifest.evidence.merge_base_sha],
      ["after", manifest.evidence.head_sha],
    ]) {
      if (
        (role === "before" && file.status === "added") ||
        (role === "after" && file.status === "removed")
      ) {
        if (supplied?.[role] !== null) delivered = false;
        continue;
      }
      const entry = entries.find(
        (item) => item.path === name && item.revision === revision,
      );
      const blob = entry && manifest.blobs[entry.oid];
      if (
        !entry ||
        !blob ||
        entry.unavailable ||
        blob.unavailable ||
        !manifest.required.includes(entry.id)
      )
        throw Error("Required planning input is unavailable");
      required.add(entry.oid);
      const content = supplied?.[role];
      if (
        typeof content !== "string" ||
        Buffer.byteLength(content) !== blob.bytes ||
        crypto.createHash("sha256").update(content).digest("hex") !==
          blob.sha256
      )
        delivered = false;
    }
  }
  if (!delivered) {
    const result = JSON.parse(
      execFileSync(
        "node",
        [
          path.join(__dirname, "../Bundle/Validate.cjs"),
          "ReviewInput/Bundle/Manifest.json",
          "ReviewCoverage/Reads.jsonl",
          digest,
          "--missing",
        ],
        { encoding: "utf8", timeout: 60000 },
      ),
    );
    if (
      result.missing.some((gap) =>
        required.has(entries.find((entry) => entry.id === gap.id).oid),
      )
    )
      throw Error("Changed planning inputs lack complete review delivery");
  }
}
process.stdout.write(
  JSON.stringify({
    complete: true,
    inputs: expected.length,
    inline: delivered,
  }),
);
