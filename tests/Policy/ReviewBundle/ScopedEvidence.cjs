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
    ["Legacy.txt", "legacy encoded source plus text", false],
    ["Unicode.txt", "valid utf8 source", true],
    ["Oversized.txt", "patch exceeds output allowance", false],
    ["Notes.txt", "renamed excluded acceptance", false],
    ["LegacyTail.txt", "nonutf8 outside selected hunk", false],
    ["Native.SLDPRT", "native artifact and text", false],
    ["Evidence/Acceptance.json", "excluded acceptance evidence", false],
    ["Security.py", "advanced target", false],
    [
      "Documentation/Planning/Generated/Tasks.md",
      "small unverified view",
      false,
    ],
    [
      "Documentation/Planning/Generated/Unsupported.md",
      "unverified generated source",
      false,
    ],
  ]) {
    const withText =
      /^(Oversized\.txt|Notes\.txt|Legacy\.txt|Native\.SLDPRT|Evidence\/Acceptance\.json)$/.test(
        filename,
      );
    fs.mkdirSync(path.join(root, "ReviewInput"));
    const result = JSON.parse(
      execFileSync(
        python,
        [
          "-c",
          "import json,sys;from Bundle.BuildBundle import BuildBundle;from Approval.ReadDecision import ReadDecision;r=json.loads(sys.argv[1]);c=json.loads(BuildBundle(r['Evidence'],json.loads(sys.argv[2]),r['FileList'],r['Settings'],None));c.update(settings={'BlockingPriorities':['P1','P2'],'MinimumScore':4},approval_gate={'passed':True});print(json.dumps({'context':c,'eligible':ReadDecision({'complete':True,'scope_matches':True,'score':5,'findings':[]},c)['eligible']}))",
          JSON.stringify({
            ...request,
            Evidence:
              body === "advanced target"
                ? { ...request.Evidence, base_sha: request.Evidence.head_sha }
                : request.Evidence,
            Settings: {
              ...request.Settings,
              Model: "fixture",
              ReasoningEffort: "medium",
            },
            FileList: [
              {
                filename,
                status:
                  filename === "Notes.txt"
                    ? "renamed"
                    : [
                          "LegacyTail.txt",
                          "Documentation/Planning/Generated/Tasks.md",
                        ].includes(filename)
                      ? "modified"
                      : "added",
                ...(filename === "Notes.txt"
                  ? { previous_filename: "Evidence/Previous.json" }
                  : {}),
              },
              ...(withText
                ? [{ filename: "Security.py", status: "added" }]
                : []),
            ],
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
    const context = result.context;
    assert.equal(result.eligible, complete);
    CheckPacket(root, scripts, context, complete);
  }
}

function CheckPacket(root, scripts, context, complete) {
  const filename = context.files[0].path;
  if (filename === "Oversized.txt")
    assert.deepEqual(context.review_scope.unavailable_diffs, [filename]);
  if (filename === "LegacyTail.txt") {
    assert.deepEqual(context.review_scope.material_excluded, [filename]);
    assert.ok(
      context.review_scope.files.some(
        (entry) => entry.path === filename && !entry.truncated,
      ),
    );
  }
  if (context.files.length > 1) {
    assert.deepEqual(context.review_scope.material_excluded, [filename]);
    assert.ok(context.review_scope.selected_files > 0);
  }
  if (filename === "LongLine.py") {
    assert.equal(context.review_scope.selected_files, 0);
    assert.equal(context.review_scope.outside_scope_files, 1);
  }
  if (filename.startsWith("Documentation/Planning/Generated/"))
    assert.deepEqual(context.bundle.generated_unverified, [filename]);
  if (filename === "Documentation/Planning/Generated/Tasks.md")
    assert.ok(
      context.review_scope.files.some(
        (entry) => entry.path === filename && entry.truncated,
      ),
    );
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

module.exports = { CheckEvidence };
