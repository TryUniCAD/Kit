const { createHash } = require("node:crypto");
const { execFileSync } = require("node:child_process");
const fs = require("node:fs");

async function install() {
  const targets = {
    arm64: [
      "aarch64",
      "7669c881b78669b5f13ddb99996b5cef3fb10dab5b69f43be31d19e82e9cd62b",
    ],
    x64: [
      "x86_64",
      "d78619030c1b8d0a4d9c9c67667c1bfa23ad9d9edc63d87ffeaa86796f3d868c",
    ],
  };
  const target = targets[process.arch];
  if (process.platform !== "linux" || !target)
    throw new Error("Unsupported code host platform");
  const name = `codex-code-mode-host-${target[0]}-unknown-linux-musl`;
  const response = await fetch(
    `https://github.com/openai/codex/releases/download/rust-v0.171.0/${name}.tar.gz`,
    { signal: AbortSignal.timeout(120000) },
  );
  if (!response.ok || !response.url.startsWith("https://"))
    throw new Error("Code host download failed");
  const chunks = [];
  let size = 0;
  for await (const chunk of response.body) {
    size += chunk.length;
    if (size > 33554432) throw new Error("Code host archive exceeds limit");
    chunks.push(chunk);
  }
  const bytes = Buffer.concat(chunks);
  if (createHash("sha256").update(bytes).digest("hex") !== target[1])
    throw new Error("Code host archive integrity failed");
  if (
    execFileSync("tar", ["-tzf", "-"], {
      input: bytes,
      encoding: "utf8",
    }).trim() !== name
  )
    throw new Error("Unexpected code host archive member");
  fs.writeFileSync(
    "/usr/local/bin/codex-code-mode-host",
    execFileSync("tar", ["-xzOf", "-", name], {
      input: bytes,
      maxBuffer: 134217728,
    }),
    { mode: 0o755, flag: "wx" },
  );
}

install().catch((error) => {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 1;
});
