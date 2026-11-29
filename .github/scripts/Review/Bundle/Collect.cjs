const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const { execFileSync } = require("node:child_process");
const { StoreBlob } = require("./StoreBlob.cjs");
const { BundlePath } = require("./BundlePath.cjs");

const hash = (bytes) => crypto.createHash("sha256").update(bytes).digest("hex");
const [input, destination] = process.argv.slice(2);
const request = JSON.parse(
  fs.readFileSync(BundlePath(input, [process.cwd()], true), "utf8"),
);
const root = BundlePath(destination, [process.cwd()], false);
const cache = path.resolve("ReviewBlobCache");
fs.mkdirSync(root, { recursive: false, mode: 0o700 });
fs.mkdirSync(path.join(root, "blobs"));
fs.mkdirSync(cache, { recursive: true, mode: 0o700 });
if (fs.realpathSync(cache) !== cache || fs.lstatSync(cache).isSymbolicLink())
  throw Error("Unsafe blob cache");
const revisions = [
  ...new Set([
    request.Evidence.merge_base_sha,
    request.Evidence.head_sha,
    request.Evidence.base_sha,
    request.Settings.PolicyRevision,
  ]),
];
const manifest = {
  version: 1,
  evidence: request.Evidence,
  policy: request.Settings.PolicyRevision,
  entries: [],
  blobs: {},
  required: [],
  generated: request.GeneratedProof || null,
};
const identities = new Map();
const objects = new Map();
manifest.generated_unverified = [];
let total = 0;
for (const revision of revisions) {
  if (!/^[a-f0-9]{40}$/.test(revision))
    throw Error("Invalid immutable revision");
  const tree = new TextDecoder("utf-8", { fatal: true })
    .decode(
      execFileSync("git", ["ls-tree", "-rz", "--full-tree", revision], {
        maxBuffer: 134217728,
        timeout: 30000,
      }),
    )
    .split("\0")
    .filter(Boolean);
  for (const row of tree) {
    const match = /^(\d+) (blob|commit) ([a-f0-9]{40})\t([\s\S]+)$/.exec(row);
    if (!match) throw Error("Unsupported Git tree entry");
    const [, mode, type, oid, name] = match;
    if (
      name.split("/").some((part) => !part || part === "." || part === "..") ||
      name.startsWith("/") ||
      name.includes("\\")
    )
      throw Error("Unsafe tracked path");
    const id = hash(Buffer.from(`${revision}\0${name}`));
    manifest.entries.push({ id, revision, path: name, mode, oid, type });
    identities.set(`${revision}\0${name}`, id);
    objects.set(id, oid);
    if (type !== "blob" || manifest.blobs[oid]) continue;
    const info = StoreBlob(oid, root, cache);
    total += info.bytes;
    if (total > 17179869184)
      throw Error("Complete source bundle exceeds trusted storage capacity");
    manifest.blobs[oid] = info;
  }
}
const required = new Set();
const files = request.FileList.map((file) => {
  if (typeof file.filename !== "string")
    throw Error("Invalid changed file identity");
  const previous = file.previous_filename || file.filename;
  const sources = {};
  for (const [phase, revision, name, absent] of [
    [
      "before",
      request.Evidence.merge_base_sha,
      previous,
      file.status === "added",
    ],
    [
      "after",
      request.Evidence.head_sha,
      file.filename,
      file.status === "removed",
    ],
    ["target", request.Evidence.base_sha, previous, true],
    ["target_destination", request.Evidence.base_sha, file.filename, true],
  ]) {
    const id = identities.get(`${revision}\0${name}`);
    if (!id && !absent) throw Error("Required changed source missing");
    if (id) {
      if (!Object.hasOwn(request.GeneratedProof?.files || {}, file.filename))
        required.add(id);
      sources[phase] = id;
    } else sources[phase] = null;
  }
  if (
    file.filename.startsWith("Documentation/Planning/Generated/") &&
    !Object.hasOwn(request.GeneratedProof?.files || {}, file.filename) &&
    Object.values(sources).some(
      (id) => id && manifest.blobs[objects.get(id)]?.bytes > 160000,
    )
  )
    manifest.generated_unverified.push(file.filename);
  return {
    ...(Object.hasOwn(request.GeneratedProof?.files || {}, file.filename)
      ? { verified_generated: request.GeneratedProof.files[file.filename] }
      : {}),
    path: file.filename,
    status: file.status,
    ...(file.previous_filename ? { previous_path: previous } : {}),
    sources,
  };
});
if (files.length !== request.FileList.length)
  throw Error("Changed source inventory mismatch");
const policies = [
  "AGENTS.md",
  "Roadmap.md",
  ".agents/skills/standard-pr-practice/SKILL.md",
  "Documentation/Planning/Generated/Tasks.md",
  "Documentation/Planning/Generated/Deliveries.md",
  "Documentation/Reference/Operations/CadSuccessCriteria.md",
];
const policy = policies.map((name) => {
  const id = identities.get(`${request.Settings.PolicyRevision}\0${name}`);
  if (!id) throw Error(`Required policy missing: ${name}`);
  required.add(id);
  return { path: name, id };
});
manifest.required = [...required];
const content = JSON.stringify(manifest);
fs.writeFileSync(path.join(root, "Manifest.json"), content, {
  flag: "wx",
  mode: 0o400,
});
process.stdout.write(
  JSON.stringify({
    sha256: hash(Buffer.from(content)),
    entries: manifest.entries.length,
    blobs: Object.keys(manifest.blobs).length,
    bytes: total,
    required: manifest.required.length,
    generated_unverified: manifest.generated_unverified,
    policy,
    files,
  }),
);
