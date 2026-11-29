const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const zlib = require("node:zlib");
const { execFileSync } = require("node:child_process");

function StoreBlob(oid, root, cache) {
  if (!/^[a-f0-9]{40}$/.test(oid)) throw Error("Invalid Git blob identity");
  const cached = path.join(cache, oid);
  let bytes;
  try {
    if (
      !fs.lstatSync(cached).isFile() ||
      fs.lstatSync(cached).size > 135266304 ||
      fs.realpathSync(cached) !== cached
    )
      throw Error("Unsafe cache entry");
    bytes = zlib.gunzipSync(fs.readFileSync(cached), {
      maxOutputLength: 134217728,
    });
    if (
      crypto
        .createHash("sha1")
        .update(`blob ${bytes.length}\0`)
        .update(bytes)
        .digest("hex") !== oid
    )
      bytes = undefined;
  } catch {
    bytes = undefined;
  }
  if (!bytes) {
    bytes = execFileSync("git", ["cat-file", "blob", oid], {
      maxBuffer: 134217728,
      timeout: 30000,
    });
    if (
      crypto
        .createHash("sha1")
        .update(`blob ${bytes.length}\0`)
        .update(bytes)
        .digest("hex") !== oid
    )
      throw Error("Git blob integrity failure");
    const temporary = path.join(cache, `${oid}.${process.pid}.tmp`);
    fs.writeFileSync(temporary, zlib.gzipSync(bytes), {
      flag: "wx",
      mode: 0o400,
    });
    fs.renameSync(temporary, cached);
  }
  fs.copyFileSync(
    cached,
    path.join(root, "blobs", oid),
    fs.constants.COPYFILE_EXCL,
  );
  let text = !bytes.includes(0);
  try {
    new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  } catch {
    text = false;
  }
  return {
    bytes: bytes.length,
    sha256: crypto.createHash("sha256").update(bytes).digest("hex"),
    text,
  };
}

module.exports = { StoreBlob };
