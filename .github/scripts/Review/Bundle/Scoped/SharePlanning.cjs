function SharePlanning(file) {
  if (!file.before || !file.after) return file;
  const before = file.before.split(/(?<=\n)/);
  const after = file.after.split(/(?<=\n)/);
  const positions = new Map();
  for (const [index, line] of after.entries())
    positions.set(line, positions.has(line) ? -1 : index);
  const segments = [];
  let left = 0;
  let right = 0;
  for (let index = 0; index < before.length; index++) {
    const match = positions.get(before[index]);
    if (match === undefined || match < right) continue;
    let length = 1;
    while (
      index + length < before.length &&
      before[index + length] === after[match + length]
    )
      length++;
    if (length < 3) continue;
    if (index > left || match > right)
      segments.push({
        before: before.slice(left, index).join(""),
        after: after.slice(right, match).join(""),
      });
    segments.push({ unchanged: before.slice(index, index + length).join("") });
    left = index + length;
    right = match + length;
    index = left - 1;
  }
  if (!segments.length) return file;
  if (left < before.length || right < after.length)
    segments.push({
      before: before.slice(left).join(""),
      after: after.slice(right).join(""),
    });
  const shared = { path: file.path, segments };
  return Buffer.byteLength(JSON.stringify(shared)) <
    Buffer.byteLength(JSON.stringify(file))
    ? shared
    : file;
}

module.exports = { SharePlanning };
