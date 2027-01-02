const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const assert = require("node:assert/strict");
const { execFileSync, spawnSync } = require("node:child_process");
const { CheckEvidence } = require("./ScopedEvidence.cjs");
const scripts = path.resolve(
  __dirname,
  "../../../.github/scripts/Review/Bundle",
);
assert.equal(path.resolve(process.argv[2]), scripts);
const root = fs.mkdtempSync(path.join(os.tmpdir(), "KitScopedReview-"));
const run = (args) =>
  execFileSync("node", [path.join(scripts, args[0]), ...args.slice(1)], {
    cwd: root,
    encoding: "utf8",
    stdio: "pipe",
  });
const git = (args) =>
  execFileSync("git", args, {
    cwd: root,
    encoding: "utf8",
    stdio: "pipe",
  }).trim();
const write = (name, value) => {
  fs.mkdirSync(path.dirname(path.join(root, name)), { recursive: true });
  fs.writeFileSync(path.join(root, name), value);
};
try {
  git(["init", "-q", "--initial-branch=fix/scoped-review-fixture"]);
  git(["config", "user.name", "Scoped fixture"]);
  git(["config", "user.email", "scope@example.invalid"]);
  for (const name of [
    "AGENTS.md",
    "Roadmap.md",
    ".agents/skills/standard-pr-practice/SKILL.md",
    "Documentation/Planning/Generated/Tasks.md",
    "Documentation/Planning/Generated/Deliveries.md",
    "Documentation/Reference/Operations/CadSuccessCriteria.md",
  ])
    write(name, "trusted policy fixture\n");
  write("AGENTS.md", "trusted policy fixture\n".repeat(7000));
  write("Receipt.md", "immutable fixture acceptance receipt\n");
  write("LargeReceipt.md", "receipt content\n".repeat(8000));
  write("Source.py", "before\n");
  write("Authentication.py", "unchanged = True\n");
  write(
    "Documentation/Planning/Generated/Manifest.json",
    '{"SourceHashes":{}}',
  );
  write("re/automation/Planning/Build.py", "print('trusted fixture')\n");
  write("Evidence/Previous.json", "acceptance row\n".repeat(20000));
  write(".gitattributes", "LegacyTail.txt diff\n");
  write(
    "LegacyTail.txt",
    Buffer.concat([
      Buffer.from("before\n" + "same\n".repeat(100)),
      Buffer.from([0xe9, 0x0a]),
    ]),
  );
  git(["add", "."]);
  git(["commit", "-qm", "before"]);
  const before = git(["rev-parse", "HEAD"]);
  write("Source.py", "after\n".repeat(20000));
  write(
    "Documentation/Planning/Generated/Tasks.md",
    "view row\n".repeat(12000),
  );
  write("re/automation/Planning/Build.py", "print('changed fixture')\n");
  git(["mv", "Evidence/Previous.json", "Notes.txt"]);
  git(["mv", "Authentication.py", "Boundary.py"]);
  write("Boundary.py", "unchanged = True\nchanged = True\n");
  write(".github/workflows/Build.yml", "name: Build\n");
  write(".github/scripts/Review/Prompt.md", "Assess the changed contract.\n");
  write(".github/config/Scanner.patch", "+change scanner input\n");
  write("pyproject.toml", '[project]\nname = "fixture"\n');
  write("Request.py", "authorize(request)\n");
  write("Authors.md", "Project contributors\n");
  write("SourceTwo.py", "second\n".repeat(20000));
  write("ZCoverage.py", "assert valid_output\n");
  const balanced = [
    "ModelA.py",
    "ModelB.py",
    "TestA.py",
    "TestB.py",
    "TestC.py",
  ];
  for (const name of balanced)
    write(
      name,
      name.startsWith("Model")
        ? "sample = 1\n".repeat(4400)
        : "assert sample\n",
    );
  write(
    "LegacyTail.txt",
    Buffer.concat([
      Buffer.from("after\n" + "same\n".repeat(100)),
      Buffer.from([0xe9, 0x0a]),
    ]),
  );
  write("Security.py", "permission = restricted\n");
  write("Notes.md", "release notes\n".repeat(10000));
  write("Adapter.py", "result = validated_input\n".repeat(150));
  write("Legacy.txt", Buffer.from([0x63, 0x61, 0x66, 0xe9, 0x0a]));
  write("Unicode.txt", "caf\u00e9\n".repeat(500));
  write("Oversized.txt", Buffer.alloc(134217729, 0x78));
  write("Native.SLDPRT", Buffer.from([0, 1, 2, 3]));
  write("Evidence/Acceptance.json", "x".repeat(100000) + "\n");
  write("Measurements.json", JSON.stringify({ rows: "x".repeat(100000) }));
  write("Results.json", JSON.stringify({ rows: "x".repeat(100000) }));
  write("LongLine.py", "x".repeat(100000) + "\n");
  write(
    "Documentation/Planning/Generated/Unsupported.md",
    "unverified\n".repeat(20000),
  );
  git(["add", "."]);
  git([
    "update-index",
    "--add",
    "--cacheinfo",
    "160000",
    "1".repeat(40),
    "MissingModule",
  ]);
  git(["commit", "-qm", "after"]);
  const head = git(["rev-parse", "HEAD"]);
  const evidence = {
    head_sha: head,
    base_sha: before,
    merge_base_sha: before,
    review_id: "review:process-fixture",
  };
  write(
    "Request.json",
    JSON.stringify({
      Evidence: evidence,
      Settings: {
        ...JSON.parse(
          fs.readFileSync(
            path.resolve(
              __dirname,
              "../../../.agents/skills/standard-pr-practice/ReviewBot.json",
            ),
          ),
        ).AccountReview,
        PolicyRevision: before,
      },
      FileList: [
        { filename: "Source.py", status: "modified" },
        { filename: "Security.py", status: "added" },
        { filename: "Notes.md", status: "added" },
        { filename: "Adapter.py", status: "added" },
      ],
    }),
  );
  if (process.platform !== "win32") {
    write(
      "docker",
      "#!/usr/bin/env python3\n" +
        fs.readFileSync(
          path.resolve(__dirname, "../ReviewRuntime/ScopedTransport.py"),
          "utf8",
        ),
    );
    fs.chmodSync(path.join(root, "docker"), 0o700);
    fs.cpSync(scripts, path.join(root, ".github/scripts/Review/Bundle"), {
      recursive: true,
    });
  }
  CheckEvidence(
    root,
    scripts,
    JSON.parse(fs.readFileSync(path.join(root, "Request.json"))),
  );
  const crowded = JSON.parse(fs.readFileSync(path.join(root, "Request.json")));
  write(
    "Balanced.json",
    JSON.stringify({
      ...crowded,
      FileList: balanced.map((filename) => ({ filename, status: "added" })),
    }),
  );
  const reclaimed = JSON.parse(
    run(["Collect.cjs", "Balanced.json", "BalancedBundle"]),
  ).review_scope;
  assert.equal(reclaimed.selected_files, balanced.length);
  assert.ok(reclaimed.selected_bytes <= reclaimed.limit_bytes);
  assert.ok(reclaimed.files.every((entry) => !entry.truncated));
  crowded.FileList.push(
    { filename: "SourceTwo.py", status: "added" },
    { filename: "ZCoverage.py", status: "added" },
  );
  write("Crowded.json", JSON.stringify(crowded));
  const expanded = JSON.parse(
    run(["Collect.cjs", "Crowded.json", "CrowdedBundle"]),
  ).review_scope;
  assert.ok(expanded.selected_bytes > 36000);
  assert.ok(expanded.selected_bytes <= expanded.limit_bytes);
  assert.ok(
    expanded.files.some(
      (entry) => entry.path === "ZCoverage.py" && !entry.truncated,
    ),
  );
  fs.mkdirSync(path.join(root, "ReviewInput"));
  const summary = JSON.parse(
    run(["Collect.cjs", "Request.json", "ReviewInput/Bundle"]),
  );
  const scope = summary.review_scope;
  assert.equal(scope.mode, "adaptive-diff");
  assert.equal(scope.files[0].path, "Security.py");
  assert.equal(scope.high_risk, true);
  assert.equal(scope.limit_bytes, 120000);
  assert.ok(scope.selected_bytes <= scope.limit_bytes);
  assert.ok(
    Buffer.byteLength(
      JSON.stringify(scope.files.find((entry) => entry.path === "Notes.md")),
    ) <= 36000,
  );
  assert.equal(scope.files[1].path, "Adapter.py");
  assert.equal(scope.files[1].truncated, false);
  assert.ok(
    scope.files.findIndex((entry) => entry.path === "Source.py") <
      scope.files.findIndex((entry) => entry.path === "Notes.md"),
  );
  assert.ok(scope.files.some((entry) => entry.truncated));
  assert.ok(scope.material_excluded.includes("Notes.md"));
  const context = {
    evidence,
    title: "bounded change",
    body: "fixture\n".repeat(400) + "required acceptance at the end",
    policy_sha: before,
    mention_comment: 123,
    repository_name: "example/repository",
    approval_gate: { passed: true, reason: "Ready for review" },
    settings: { BlockingPriorities: ["P1", "P2"], MinimumScore: 4 },
    review_scope: scope,
    review_runtime: { budget_cents: 120, target_cents: 20 },
    bundle: summary,
    input_complete: false,
    files: summary.files,
  };
  write("ReviewInput/Context.json", JSON.stringify(context));
  assert.throws(() => run(["Scoped/BuildScoped.cjs", "0".repeat(64)]));
  run(["Scoped/BuildScoped.cjs", summary.sha256]);
  const prompt = fs.readFileSync(
    path.join(root, "ReviewInput/Prompt.txt"),
    "utf8",
  );
  assert.ok(Buffer.byteLength(prompt) <= 1000000);
  assert.ok(scope.budget.can_run);
  assert.ok(Buffer.byteLength(prompt) <= scope.budget.prompt_limit_bytes);
  assert.equal(scope.budget.reserved_output_units, 300000);
  assert.ok(scope.budget.run_units < 1200000);
  assert.ok(prompt.includes("permission = restricted"));
  assert.ok(prompt.includes("Policy: AGENTS.md\ntrusted policy fixture"));
  assert.ok(prompt.includes('"policy_complete":true'));
  assert.ok(prompt.includes("required acceptance at the end"));
  assert.ok(prompt.includes('"description_complete":true'));
  assert.match(prompt, /never claim excluded material was reviewed/);
  write(
    "ReviewInput/Context.json",
    JSON.stringify({ ...context, input_complete: true }),
  );
  assert.throws(() => run(["Scoped/CheckScope.cjs", summary.sha256]));
  write("ReviewInput/Context.json", JSON.stringify(context));
  assert.equal(
    JSON.parse(run(["Scoped/CheckScope.cjs", summary.sha256])).complete,
    true,
  );
  write("ReviewInput/Prompt.txt", prompt + "tampered");
  assert.throws(() => run(["Scoped/CheckScope.cjs", summary.sha256]));
  write("ReviewInput/Prompt.txt", prompt);
  context.review_scope = { ...scope, selected_files: 0 };
  write("ReviewInput/Context.json", JSON.stringify(context));
  assert.throws(() => run(["Scoped/CheckScope.cjs", summary.sha256]));
  context.review_scope = scope;
  context.review_runtime = {
    ...context.review_runtime,
    review_mode: "adaptive-diff",
    model: "gpt-6.1-terra",
    reasoning_effort: "medium",
    service_tier: "default",
  };
  write("ReviewInput/Context.json", JSON.stringify(context));
  if (process.platform !== "win32") {
    const python = "python3";
    fs.mkdirSync(path.join(root, "ReviewOutput"));
    write("Files.json", "[]");
    const initialUsage = fs.readFileSync(
      path.join(root, "ReviewUsage/Usage.json"),
    );
    for (const scenario of [
      "success",
      "budget",
      "token",
      "blocking",
      "approved",
      "partial",
      "provider",
      "category",
      "event_category",
      "malicious_category",
      "http_failure",
      "authentication",
      "connection",
      "limited",
      "model",
      "context",
      "service",
      "configuration",
      "certificate",
      "denied",
      "invalid",
      "missing",
      "unsupported",
      "timeout",
    ]) {
      fs.rmSync(path.join(root, "ReviewOutput/Report.json"), { force: true });
      fs.writeFileSync(path.join(root, "ReviewUsage/Usage.json"), initialUsage);
      const runtime = {
        ...context.review_runtime,
        review_mode: "adaptive-diff",
        bundle_sha256: summary.sha256,
      };
      execFileSync(
        python,
        [
          "-P",
          "-c",
          "import json,os,sys;from pathlib import Path;from Runtime.RunProcess import RunProcess;RunProcess(json.loads(sys.argv[1]),Path('ReviewInput/Prompt.txt').read_text(),0.1 if os.environ['KIT_SCOPED_CASE']=='timeout' else 30)",
          JSON.stringify(runtime),
        ],
        {
          cwd: root,
          stdio: "pipe",
          timeout: 60000,
          env: {
            ...process.env,
            PATH: root + path.delimiter + process.env.PATH,
            PYTHONPATH: path.dirname(scripts),
            GITHUB_RUN_ID: "1",
            GITHUB_RUN_ATTEMPT: "1",
            REVIEW_BUDGET_CENTS: "120",
            KIT_SCOPED_CASE: scenario,
          },
        },
      );
      execFileSync(
        python,
        [
          path.join(scripts, "../Validate.py"),
          "ReviewOutput/Report.json",
          "ReviewInput/Context.json",
        ],
        { cwd: root, stdio: "pipe" },
      );
      const report = JSON.parse(
        fs.readFileSync(path.join(root, "ReviewOutput/Report.json")),
      );
      assert.equal(report.complete, scenario !== "partial");
      const publication = JSON.parse(
        execFileSync(
          python,
          [
            "-P",
            "-m",
            "Publication.BuildReview",
            "ReviewInput/Context.json",
            "ReviewOutput/Report.json",
            "Files.json",
          ],
          {
            cwd: root,
            encoding: "utf8",
            env: {
              ...process.env,
              PYTHONPATH: path.dirname(scripts),
              GITHUB_RUN_ID: "12345",
            },
            stdio: "pipe",
            timeout: 30000,
          },
        ),
      );
      const { body, event } = publication.review;
      assert.ok(body.includes("| Model | gpt-6.1-terra / medium reasoning |"));
      assert.ok(
        body.includes(
          `| Truncated diffs | ${scope.files.filter((entry) => entry.truncated).length} |`,
        ),
      );
      assert.match(body, /\*\*Why [^*]+\*\* — [^\n]+/);
      assert.ok(body.indexOf("**Why ") < body.indexOf("<details>"));
      assert.ok(
        body.includes(
          `Selected ${scope.selected_files} of ${scope.changed_files} changed files`,
        ),
      );
      assert.ok(
        body.endsWith(
          "\n\nMention comment: 123\n\nReview snapshot: review:process-fixture",
        ),
      );
      assert.doesNotMatch(
        body,
        /budget|spending|private service details|No findings reported/i,
      );
      const usage = JSON.parse(
        fs.readFileSync(path.join(root, "ReviewUsage/Usage.json")),
      );
      assert.equal(usage.status, "completed");
      assert.equal(usage.attempts.length, 1);
      if (
        ["category", "event_category", "malicious_category"].includes(scenario)
      ) {
        const diagnostics = fs.readFileSync(
          path.join(root, "ReviewOutput/Diagnostics.json"),
          "utf8",
        );
        const retained =
          JSON.stringify(report) + JSON.stringify(usage) + diagnostics;
        assert.equal(retained.includes("fixture credential"), false);
        assert.equal(usage.execution_status, "failed");
        assert.equal(report.scope_matches, false);
        assert.equal(
          usage.failure_category,
          scenario === "malicious_category" ? "unknown" : "model_unavailable",
        );
        assert.equal(
          JSON.parse(diagnostics).events[
            scenario === "malicious_category"
              ? "failure_event_unknown"
              : "failure_event_model_unavailable"
          ],
          1,
        );
      }

      if (scenario === "http_failure") {
        const diagnostics = fs.readFileSync(
          path.join(root, "ReviewOutput/Diagnostics.json"),
          "utf8",
        );
        assert.equal(
          (
            JSON.stringify(report) +
            JSON.stringify(usage) +
            diagnostics
          ).includes("fixture credential"),
          false,
        );
        assert.equal(usage.execution_status, "failed");
        assert.equal(usage.failure_category, "unknown");
        assert.equal(report.scope_matches, false);
      }
      const diagnostics = JSON.parse(
        fs.readFileSync(path.join(root, "ReviewOutput/Diagnostics.json")),
      );
      assert.equal(diagnostics.report_available, true);
      assert.equal(diagnostics.assessment_available, report.score !== null);
      const slot = spawnSync(python, ["-P", "-m", "Usage.CheckSlot"], {
        cwd: root,
        encoding: "utf8",
        env: { ...process.env, PYTHONPATH: path.dirname(scripts) },
        timeout: 10000,
      });
      assert.equal(slot.status, report.score === null ? 1 : 0, slot.stderr);
      if (scenario === "authentication")
        assert.match(slot.stderr, /could not sign in/);
      else if (report.score === null)
        assert.match(slot.stderr, /returned no assessment/);
      assert.equal(
        diagnostics.process,
        report.score !== null
          ? "success"
          : scenario === "timeout"
            ? "timeout"
            : "failure",
      );
      assert.doesNotMatch(
        JSON.stringify({ diagnostics, usage, report, publication }),
        /private service details/,
      );
      if (scenario === "success" || scenario === "approved") {
        assert.equal(report.score, 5);
        assert.equal(report.scope_matches, true);
        assert.equal(event, "APPROVE");
        assert.match(body, /Why approved/);
        assert.match(body, /The permission check rejects unauthorized writes/);
        assert.match(body, /Soundness: 5\/5/);
        continue;
      }
      if (scenario === "blocking") {
        assert.equal(report.findings[0].priority, "P2");
        assert.equal(report.score, 3);
        assert.equal(event, "REQUEST_CHANGES");
        assert.match(
          body,
          /Why changes are required\*\* — P2 — Retained fixture defect/,
        );
        assert.match(body, /Soundness: 3\/5/);
        continue;
      }
      assert.equal(event, "COMMENT");
      assert.equal(publication.eligible, false);
      assert.equal(publication.rating, "Unscored");
      assert.doesNotMatch(body, /Soundness|3\/5|### Findings/);
      assert.match(body, /Why approval was withheld/);
      if (scenario === "partial") {
        assert.match(body, /did not finish assessing/);
        assert.match(body, /Could not verify the permission check/);
        continue;
      }
      if (scenario === "unsupported") {
        assert.match(body, /below the 4\/5 approval threshold/);
        assert.match(body, /The write path needs verification/);
        continue;
      }
      assert.equal(report.score, null);
      assert.equal(report.scope_matches, false);
      assert.deepEqual(report.findings, []);
      assert.match(body, /Coverage: \*\*not assessed\*\*/);
      assert.ok(
        body.includes(
          "[Workflow log](https://github.com/example/repository/actions/runs/12345)",
        ),
      );
      if (diagnostics.events["turn.failed"]) {
        assert.equal(
          diagnostics.events["turn.started"],
          scenario === "http_failure" ? 0 : 1,
        );
        assert.equal(diagnostics.events["turn.failed"], 1);
        assert.equal(diagnostics.events["turn.completed"], 0);
        assert.equal(diagnostics.events.agent_messages, 0);
        assert.equal(usage.execution_status, "failed");
        assert.equal(usage.usage_complete, false);
        assert.equal(
          usage.completion_reason,
          {
            provider: "failed",
            http_failure: "failed",
            service: "unavailable",
            denied: "access",
          }[scenario] || scenario,
        );
      }
      assert.match(
        body,
        {
          budget: /stopped before the assessment/,
          token: /stopped before the assessment/,
          category: /model is unavailable/,
          event_category: /failed before returning an assessment/,
          malicious_category: /failed before returning an assessment/,
          http_failure: /failed before returning an assessment/,
          provider: /failed before returning an assessment/,
          authentication: /could not sign in/,
          connection: /connection to the service/,
          limited: /temporarily limited/,
          model: /model is unavailable/,
          context: /size of the input/,
          service: /service was unavailable/,
          configuration: /rejected the request settings/,
          certificate: /verify the service certificate/,
          denied: /denied access/,
          invalid: /assessment failed validation/,
          missing: /finished without returning an assessment/,
          timeout: /timed out/,
        }[scenario],
      );
    }
  }
  for (const shared of [false, true])
    require("./PlanningInputProcess.cjs").CheckPlanning(scripts, shared);
  process.stdout.write(
    "scoped collector prompt delivery and tamper process checks passed\n",
  );
} finally {
  fs.rmSync(root, { recursive: true, force: true });
}
