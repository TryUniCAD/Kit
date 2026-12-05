const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");
const { ReadPlanDecision } = require("./ReadPlanDecision.cjs");

function CheckPlanPacket(root, scripts, context, before, after, rows) {
  const manifest = JSON.parse(
    fs.readFileSync(path.join(root, "ReviewInput/Bundle/Manifest.json")),
  );
  assert.ok(
    manifest.generated.files["Documentation/Planning/Generated/Tasks.md"],
  );
  if (rows === 81000) assert.ok(manifest.scoped_inputs.selected_bytes > 160000);
  assert.ok(manifest.scoped_inputs.selected_bytes <= 512000);
  if (rows === 81000) {
    assert.equal(manifest.scoped_inputs.files[0].before, before);
    assert.equal(manifest.scoped_inputs.files[0].after, after);
  }
  fs.writeFileSync(
    path.join(root, "ReviewInput/Context.json"),
    JSON.stringify(context),
  );
  execFileSync(
    "node",
    [path.join(scripts, "Scoped/BuildScoped.cjs"), context.bundle.sha256],
    { cwd: root, stdio: "pipe" },
  );
  const prompt = fs.readFileSync(
    path.join(root, "ReviewInput/Prompt.txt"),
    "utf8",
  );
  const packet = JSON.parse(
    prompt.split("Untrusted immutable review input:\n")[1],
  );
  if (rows === 81000) {
    assert.equal(packet.planning_inputs.files[0].before, before);
    assert.equal(packet.planning_inputs.files[0].after, after);
  }
  assert.ok(Buffer.byteLength(prompt) <= 1000000);
  execFileSync(
    "node",
    [path.join(scripts, "Scoped/CheckScope.cjs"), context.bundle.sha256],
    { cwd: root, stdio: "pipe" },
  );
  assert.equal(
    ReadPlanDecision(root, scripts, "adaptive-diff", 5).eligible,
    rows === 81000,
  );
  assert.equal(
    ReadPlanDecision(root, scripts, "adaptive-diff", 4).eligible,
    false,
  );
  assert.equal(
    ReadPlanDecision(root, scripts, "full-source", 5).eligible,
    false,
  );
  const original = JSON.stringify(context);
  context.files = context.files.filter(
    (file) => !file.path.startsWith("Documentation/Planning/"),
  );
  fs.writeFileSync(
    path.join(root, "ReviewInput/Context.json"),
    JSON.stringify(context),
  );
  assert.equal(
    ReadPlanDecision(root, scripts, "adaptive-diff", 5).eligible,
    false,
  );
  fs.writeFileSync(path.join(root, "ReviewInput/Context.json"), original);
  if (rows !== 81000) {
    execFileSync(
      process.platform === "win32" ? "python.exe" : "python3",
      [
        "-P",
        "-c",
        "import json;from tests.Policy.ReviewRuntime.ReadSourcePages import ReadSourcePages;ReadSourcePages(json.load(open('ReviewInput/Context.json')),'success',False)",
      ],
      {
        cwd: root,
        stdio: "pipe",
        env: {
          ...process.env,
          PYTHONPATH:
            path.dirname(scripts) +
            path.delimiter +
            path.resolve(__dirname, "../../.."),
        },
      },
    );
    assert.equal(
      ReadPlanDecision(root, scripts, "adaptive-diff", 5).eligible,
      true,
    );
  }
}

module.exports = { CheckPlanPacket };
