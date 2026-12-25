const { execFileSync } = require("node:child_process");
const { createHash } = require("node:crypto");
const { writeFileSync } = require("node:fs");
const { join } = require("node:path");

const models = JSON.parse(
  execFileSync("codex", ["debug", "models", "--bundled"], {
    encoding: "utf8",
    maxBuffer: 4 * 1024 * 1024,
    timeout: 15000,
  }),
).models.filter((model) => model.slug === "gpt-6.1-terra");
if (models.length !== 1) throw Error("Catalog model missing or duplicated");
models[0].tool_mode = "direct";
const catalog = JSON.stringify({ models });
if (
  createHash("sha256").update(catalog).digest("hex") !==
  "5395334bec72cbbbb2a0b0a0a02739d87e078c1e9f1c99c4e35c4a829cd46d69"
)
  throw Error("Catalog integrity failure");
writeFileSync(join(__dirname, "Models.json"), catalog);
