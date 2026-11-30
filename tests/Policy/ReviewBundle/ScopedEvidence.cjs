const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");

function CheckEvidence(root, scripts, request) {
  const python = process.env.KIT_BUNDLE_PYTHON || "python3";
  for (const [filename, body, complete] of [
    ["Security.py", "scope\n".repeat(500) + "required acceptance at end", true],
    ["Security.py", "scope".repeat(5000), false],
    ["LongLine.py", "long changed line", false],
    ["MissingModule", "unavailable required source", false],
    [
      "Documentation/Planning/Generated/Unsupported.md",
      "unverified generated source",
      false,
    ],
  ]) {
    fs.mkdirSync(path.join(root, "ReviewInput"));
    const context = JSON.parse(
      execFileSync(
        python,
        [
          "-c",
          "import json,sys;from Bundle.BuildBundle import BuildBundle;r=json.loads(sys.argv[1]);print(BuildBundle(r['Evidence'],json.loads(sys.argv[2]),r['FileList'],r['Settings'],None))",
          JSON.stringify({
            ...request,
            Settings: {
              ...request.Settings,
              Model: "fixture",
              ReasoningEffort: "medium",
            },
            FileList: [{ filename, status: "added" }],
          }),
          JSON.stringify({
            title: "evidence boundary",
            body,
            changed_files: 1,
          }),
        ],
        {
          cwd: root,
          encoding: "utf8",
          stdio: "pipe",
          timeout: 120000,
          env: { ...process.env, PYTHONPATH: path.dirname(scripts) },
        },
      ),
    );
    assert.equal(context.input_complete, complete);
    if (filename === "LongLine.py") {
      assert.equal(context.review_scope.selected_files, 0);
      assert.equal(context.review_scope.outside_scope_files, 1);
    }
    if (filename.includes("Unsupported"))
      assert.deepEqual(context.bundle.generated_unverified, [filename]);
    fs.writeFileSync(
      path.join(root, "ReviewInput/Context.json"),
      JSON.stringify(context),
    );
    execFileSync(
      "node",
      [path.join(scripts, "BuildPrompt.cjs"), context.bundle.sha256],
      { cwd: root, stdio: "pipe" },
    );
    execFileSync(
      "node",
      [path.join(scripts, "Scoped/CheckScope.cjs"), context.bundle.sha256],
      { cwd: root, stdio: "pipe" },
    );
    assert.equal(
      JSON.parse(
        execFileSync(
          python,
          [
            "-c",
            "import json;from Approval.ReadDecision import ReadDecision;c=json.load(open('ReviewInput/Context.json'));c.update(settings={'BlockingPriorities':['P1','P2'],'MinimumScore':4},approval_gate={'passed':True});print(json.dumps(ReadDecision({'complete':True,'scope_matches':True,'score':5,'findings':[]},c)['eligible']))",
          ],
          {
            cwd: root,
            encoding: "utf8",
            stdio: "pipe",
            env: { ...process.env, PYTHONPATH: path.dirname(scripts) },
          },
        ),
      ),
      complete,
    );
    if (!complete) {
      context.input_complete = true;
      fs.writeFileSync(
        path.join(root, "ReviewInput/Context.json"),
        JSON.stringify(context),
      );
      assert.throws(() =>
        execFileSync(
          "node",
          [path.join(scripts, "Scoped/CheckScope.cjs"), context.bundle.sha256],
          { cwd: root, stdio: "pipe" },
        ),
      );
    }
    for (const name of ["ReviewInput", "ReviewCoverage", "ReviewUsage"])
      fs.rmSync(path.join(root, name), { recursive: true, force: true });
  }
}

module.exports = { CheckEvidence };
