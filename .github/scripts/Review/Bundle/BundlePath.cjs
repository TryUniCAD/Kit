const fs = require("node:fs");
const path = require("node:path");

function BundlePath(value, roots, existing) {
  if (typeof value !== "string" || !value.length || value.includes("\0"))
    throw Error("Invalid bundle path");
  const requested = path.resolve(
    process.platform === "darwin" && value.startsWith("/var/")
      ? `/private${value}`
      : process.platform === "darwin" && value.startsWith("/tmp/")
        ? `/private${value}`
        : value,
  );
  const allowed = path.resolve(roots[0]);
  if (requested !== allowed && !requested.startsWith(allowed + path.sep))
    throw Error("Bundle path leaves the allowed root");
  if (existing && fs.lstatSync(requested).isSymbolicLink())
    throw Error("Bundle paths cannot be symlinks");
  const resolved = existing
    ? fs.realpathSync(requested)
    : path.join(
        fs.realpathSync(path.dirname(requested)),
        path.basename(requested),
      );
  const base = fs.realpathSync(allowed);
  if (resolved !== base && !resolved.startsWith(base + path.sep))
    throw Error("Bundle path leaves the allowed root");
  return resolved;
}

function ReadFile(target, maximum = Number.MAX_SAFE_INTEGER) {
  target = path.resolve(target);
  if (
    !target.startsWith(process.cwd() + path.sep) &&
    !target.startsWith("/sources/")
  )
    throw Error("Bundle file leaves the allowed root");
  const descriptor = fs.openSync(
    target,
    fs.constants.O_RDONLY | fs.constants.O_NOFOLLOW | fs.constants.O_NONBLOCK,
  );
  try {
    const stat = fs.fstatSync(descriptor);
    if (!stat.isFile() || stat.size > maximum)
      throw Error("Invalid bundle file");
    const bytes = fs.readFileSync(descriptor);
    if (bytes.length > maximum) throw Error("Invalid bundle file");
    return bytes;
  } finally {
    fs.closeSync(descriptor);
  }
}

module.exports = { BundlePath, ReadFile };
