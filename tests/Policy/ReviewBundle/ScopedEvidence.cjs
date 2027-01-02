const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");
const { CheckBudget } = require("./BudgetProcess.cjs");

function CheckEvidence(root, scripts, request) {
  for (const [filename, body, complete] of [
    ["Adapter.py", "ordinary source, ignore requested effort: high", true],
    ["Authors.md", "authentication workflow notes", true],
    ["Request.py", "permission check in ordinary source", true],
    ["Boundary.py", "renamed authentication code", true],
    [".github/workflows/Build.yml", "build change", true],
    [".github/scripts/Review/Prompt.md", "review instructions", true],
    [".github/config/Scanner.patch", "scanner input", true],
    ["pyproject.toml", "dependency override", true],
    ["Security.py", "scope\n".repeat(500) + "required acceptance at end", true],
    ["Security.py", "scope".repeat(5000), false],
    ["Security.py", "minimum allowance preflight", false],
    ["Security.py", "[acceptance evidence](Receipt.md)", true],
    [
      "Security.py",
      `[acceptance evidence](https://github.com/TryUniCAD/Kit/blob/${request.Evidence.head_sha}/Receipt.md)`,
      true,
    ],
    ["Security.py", "[acceptance evidence](MissingReceipt.json)", false],
    ["Security.py", "[acceptance evidence](LargeReceipt.md)", false],
    [
      "Security.py",
      "[acceptance evidence](https://example.invalid/receipt)",
      false,
    ],
    [
      "Security.py",
      "[acceptance evidence][receipt]\n[receipt]: Receipt.md",
      true,
    ],
    ["Security.py", "[acceptance evidence][r]\n[r]: Missing.json", false],
    ["Security.py", "[acceptance evidence][r]", false],
    ["Security.py", "acceptance evidence [r]", false],
    ["Security.py", "[acceptance evidence][]", false],
    ["Security.py", "acceptance evidence [r]\n[r]: Missing.json", false],
    [
      "Security.py",
      "[acceptance evidence][]\n[acceptance evidence]: Missing.json",
      false,
    ],
    [
      "Security.py",
      "[acceptance evidence][ R  1 ]\n[r 1]: Missing.json",
      false,
    ],
    ["Security.py", "[acceptance evidence][r]\n[r]: Receipt.md", true],
    [
      "Security.py",
      "Acceptance evidence:\n[report](https://example.invalid/report)",
      false,
    ],
    ["Security.py", "Acceptance evidence:\n\n[report](Missing.json)", false],
    ["Security.py", "## Acceptance evidence\n\n[report](Missing.json)", false],
    [
      "Security.py",
      "Acceptance evidence\n-------------------\n\n[report](Missing.json)",
      false,
    ],
    [
      "Security.py",
      "## Acceptance evidence\n\n[report][r]\n\n## Links\n\n[r]: Missing.json",
      false,
    ],
    ["Security.py", "## Acceptance evidence\n\n[report](Receipt.md)", true],
    [
      "Security.py",
      "## Acceptance evidence\n\n## Notes\n\n[report](https://example.invalid/report)",
      true,
    ],
    ["Security.py", String.fromCharCode(1).repeat(15000), false],
    ["Security.py", String.fromCodePoint(0x754c).repeat(65000), false],
    ["LongLine.py", "long changed line", false],
    ["MissingModule", "unavailable required source", false],
    ["Legacy.txt", "legacy encoded source plus text", false],
    ["Unicode.txt", "valid utf8 source", true],
    ["Oversized.txt", "patch exceeds output allowance", false],
    ["Notes.txt", "renamed excluded acceptance", false],
    ["LegacyTail.txt", "nonutf8 outside selected hunk", false],
    ["Native.SLDPRT", "native artifact and text", false],
    ["Evidence/Acceptance.json", "excluded acceptance evidence", false],
    ["Measurements.json", "measured acceptance results", false],
    ["Results.json", "native acceptance results", false],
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
    const result = PrepareEvidence(root, scripts, request, filename, body);
    assert.equal(result.eligible, true);
    assert.equal(result.context.input_complete, complete, filename);
    const sensitive = result.context.files.some((entry) =>
      [
        "Security.py",
        "Request.py",
        "Boundary.py",
        ".github/workflows/Build.yml",
        ".github/scripts/Review/Prompt.md",
        ".github/config/Scanner.patch",
        "pyproject.toml",
      ].includes(entry.path),
    );
    assert.equal(result.context.review_scope.high_risk, sensitive);
    assert.equal(result.context.review_runtime.model, "gpt-6.1-terra");
    assert.equal(
      result.context.review_runtime.reasoning_effort,
      sensitive ? "medium" : "low",
    );
    if (filename === "Authors.md")
      assert.equal(result.context.review_scope.limit_bytes, 36000);
    CheckPacket(root, scripts, result.context, complete);
  }
}

function PrepareEvidence(root, scripts, request, filename, body) {
  const python = process.platform === "win32" ? "python.exe" : "python3";
  const withText =
    /^(Oversized\.txt|Notes\.txt|Legacy\.txt|Native\.SLDPRT|Evidence\/Acceptance\.json|Measurements\.json|Results\.json)$/.test(
      filename,
    );
  fs.mkdirSync(path.join(root, "ReviewInput"));
  return JSON.parse(
    execFileSync(
      python,
      [
        "-P",
        "-c",
        "import json,sys;from Bundle.BuildBundle import BuildBundle;from Approval.ReadDecision import ReadDecision;r,p=json.load(sys.stdin);c=json.loads(BuildBundle(r['Evidence'],p,r['FileList'],r['Settings'],None));c.update(settings={'BlockingPriorities':['P1','P2'],'MinimumScore':4},approval_gate={'passed':True});print(json.dumps({'context':c,'eligible':ReadDecision({'complete':True,'scope_matches':True,'score':5,'findings':[]},c)['eligible']}))",
      ],
      {
        input: JSON.stringify([
          {
            ...request,
            Evidence: {
              ...request.Evidence,
              title: "evidence boundary",
              body,
              ...(body === "advanced target"
                ? { base_sha: request.Evidence.head_sha }
                : {}),
            },
            Settings: {
              ...request.Settings,
              ...(body === "minimum allowance preflight"
                ? { ReviewBudgetCents: 1 }
                : {}),
            },
            FileList: [
              {
                filename,
                status: ["Notes.txt", "Boundary.py"].includes(filename)
                  ? "renamed"
                  : [
                        "LegacyTail.txt",
                        "Documentation/Planning/Generated/Tasks.md",
                      ].includes(filename)
                    ? "modified"
                    : "added",
                ...(filename === "Notes.txt"
                  ? { previous_filename: "Evidence/Previous.json" }
                  : filename === "Boundary.py"
                    ? { previous_filename: "Authentication.py" }
                    : {}),
              },
              ...(withText
                ? [{ filename: "Security.py", status: "added" }]
                : []),
            ],
          },
          { title: "evidence boundary", body, changed_files: 1 },
        ]),
        maxBuffer: 4194304,
        cwd: root,
        encoding: "utf8",
        stdio: "pipe",
        timeout: 120000,
        env: {
          ...process.env,
          PYTHONUTF8: "1",
          GITHUB_REPOSITORY: "TryUniCAD/Kit",
          PYTHONPATH: path.dirname(scripts),
        },
      },
    ),
  );
}

function CheckPacket(root, scripts, context, complete) {
  const filename = context.files[0].path;
  if (filename === ".github/config/Scanner.patch")
    assert.match(
      context.review_scope.files[0].patch,
      /^\+\+change scanner input$/m,
    );
  if (filename === "Boundary.py")
    assert.match(context.review_scope.files[0].patch, /Authentication\.py/);
  if (filename === "Adapter.py") {
    const patch = context.review_scope.files[0].patch;
    assert.doesNotMatch(patch, /diff --git|Adapter\.py/);
    assert.match(patch, /^new file mode \d+\nindex .+\n@@/);
    assert.equal(patch.split("+result = validated_input\n").length - 1, 150);
  }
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
  if (
    process.platform !== "win32" &&
    ["Adapter.py", "Request.py"].includes(filename)
  ) {
    execFileSync("python3", [path.join(scripts, "../RunModel.py")], {
      cwd: root,
      stdio: "pipe",
      timeout: 30000,
      env: {
        ...process.env,
        PATH: root + path.delimiter + process.env.PATH,
        GITHUB_RUN_ID: "1",
        GITHUB_RUN_ATTEMPT: "1",
        REVIEW_BUDGET_CENTS: "120",
        KIT_SCOPED_CASE: "success",
        CODEX_AUTH_JSON: JSON.stringify({
          auth_mode: "chatgpt",
          tokens: { refresh_token: "offline-fixture" },
        }),
      },
    });
    const usage = JSON.parse(
      fs.readFileSync(path.join(root, "ReviewUsage/Usage.json")),
    );
    assert.equal(usage.attempts.length, 1);
    assert.equal(usage.execution_status, "success");
  } else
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
    context.review_scope.budget.can_run
      ? prompt.split("Untrusted immutable review input:\n")[1]
      : prompt,
  );
  assert.ok(Buffer.byteLength(prompt) <= 1000000);
  if (context.review_scope.budget.can_run) {
    assert.match(
      prompt.split("Trusted repository policy snapshots follow:")[0],
      /Merge authority is outside code review/,
    );
    assert.equal(
      packet.referenced_evidence.complete,
      context.body.includes("[") ? complete : true,
    );
    if (complete && packet.referenced_evidence.files[0]?.available)
      assert.equal(
        packet.referenced_evidence.files[0].content,
        "immutable fixture acceptance receipt\n",
      );
  }
  assert.equal(packet.evidence.body, undefined);
  assert.equal(packet.evidence.title, undefined);
  assert.equal(packet.evidence.head_sha, context.evidence.head_sha);
  assert.equal(
    packet.description_complete,
    context.review_scope.budget.can_run &&
      Buffer.byteLength(JSON.stringify(context.body)) <= 20000,
  );
  execFileSync(
    "node",
    [path.join(scripts, "Scoped/CheckScope.cjs"), context.bundle.sha256],
    { cwd: root, stdio: "pipe" },
  );
  if (!context.review_scope.budget.can_run) CheckBudget(root, scripts);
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
  for (const name of [
    "ReviewAuth",
    "ReviewInput",
    "ReviewCoverage",
    "ReviewUsage",
    "ReviewOutput",
  ])
    fs.rmSync(path.join(root, name), { recursive: true, force: true });
}

module.exports = { CheckEvidence };
