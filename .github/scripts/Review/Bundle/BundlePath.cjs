const fs = require("node:fs");
const path = require("node:path");

function BundlePath(value, roots, existing) {
  if (typeof value !== "string" || !value.length || value.includes("\0"))
    throw Error("Invalid bundle path");
  const requested = path.resolve(value);
  if (existing && fs.lstatSync(requested).isSymbolicLink())
    throw Error("Bundle paths cannot be symlinks");
  const resolved = existing
    ? fs.realpathSync(requested)
    : path.join(
        fs.realpathSync(path.dirname(requested)),
        path.basename(requested),
      );
  if (
    !roots.some((root) => {
      const relative = path.relative(fs.realpathSync(root), resolved);
      return (
        relative !== ".." &&
        !relative.startsWith(`..${path.sep}`) &&
        !path.isAbsolute(relative)
      );
    })
  )
    throw Error("Bundle path leaves the allowed root");
  return resolved;
}

module.exports = { BundlePath };
