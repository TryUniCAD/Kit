const Phases = require("../CiPhases.json");
const WorkflowRoot = ".github/workflows/";
const WorkflowPath = WorkflowRoot + "PullRequest.yml";
const QueuePath = WorkflowRoot + "MergeQueue.yml";
const QueueGate = "Merge queue acceptance";
const QueueJobs = [
  "Queue workload admission",
  "Run the complete test suite",
  "Test suite / Plan",
  "Test suite / Report",
  "Test suite / Platform (windows-2025)",
  "Test suite / Platform (windows-2025) / shard-1",
  "Test suite / Platform (windows-2025) / shard-2",
  "Test suite / Platform (windows-2025) / shard-3",
  "Test suite / Platform (windows-2025) / shard-4",
  "Test suite / Platform (macos-26)",
  "Test suite / Platform (macos-26) / shard-1",
  "Test suite / Platform (macos-26) / shard-2",
  "Test suite / Platform (macos-26) / shard-3",
  "Test suite / Platform (macos-26) / shard-4",
  "Linux kernel OOM witness",
  "Bandit",
  "Semgrep",
  "pip-audit",
  "Safety",
  "Checkov",
  "detect-secrets",
  "Syft",
  "CycloneDX SBOM",
  "dlint",
  "Gitleaks",
  "Grype",
  "OSV-Scanner",
  "Scorecard",
  "Trivy",
  "TruffleHog",
];
const ShardJobs = /^Test suite \/ Shard \(\d+\)$/;
const PreflightNames = {
  "PythonQuality.yml": "PR CI reuse (Python quality gate)",
  "PythonSteering.yml": "PR CI reuse (Python steering)",
  "ExplicitImports.yml": "PR CI reuse (Explicit imports)",
  "PathPolicies.yml": "Validation phase (PathPolicies)",
  "SteeringSync.yml": "PR CI reuse (Steering synchronization)",
  "WorkflowPins.yml": "PR CI reuse (Workflow pins)",
  "RationaleComments.yml": "Validation phase (RationaleComments)",
  "WorkflowQuality.yml": "PR CI reuse (Workflow quality)",
};
const TargetChecks = {
  "PullRequestCI.yml": "Label CI changes",
  "PullRequestTests.yml": "Label test changes",
  "PullRequestDependencies.yml": "Label dependency changes",
  "PullRequestDocumentation.yml": "Label documentation changes",
  "PullRequestSize.yml": "Label changed LOC ratio",
  "PullRequestBreakingChange.yml": "Label declared breaking changes",
  "PullRequestDirection.yml": "Label dominant change direction",
  "PullRequestDiffBreakdown.yml": "Publish diff breakdown",
};

function CiWorkflows(
  IsPull,
  IncludeAgg = false,
  Opened = false,
  Research = false,
) {
  const Event = IsPull ? "pull_request" : "merge_group";
  const Required = IsPull ? Phases.PullRequest : Phases.MergeQueue;
  const Deferred = IsPull ? Phases.MergeQueue : Phases.PullRequest;
  const Workflows = new Map(
    Object.entries(PreflightNames).map(([File, Name]) => {
      const OtherPhaseOnly = Deferred[File].filter(
        (Job) => !Required[File].includes(Job),
      );
      if (IsPull && File === "WorkflowQuality.yml")
        OtherPhaseOnly.push(
          "Research CLI Windows compatibility / ${{ matrix.group }}",
          "Native file compatibility / ${{ matrix.group }}",
        );
      return [
        WorkflowRoot + File,
        {
          event: Event,
          required: Required[File],
          optional: OtherPhaseOnly,
          skip: OtherPhaseOnly,
          preflight: Name,
        },
      ];
    }),
  );
  if (!IsPull) {
    Workflows.set(QueuePath, {
      event: Event,
      required: [QueueGate, ...QueueJobs],
      matching: [ShardJobs],
      optional: [
        "Analyze actions",
        "Analyze python",
        "Analyze javascript-typescript",
        "Analyze java-kotlin",
        "Analyze ${{ matrix.language }}",
        "CAD feature decoding session",
        "Test suite / Platform (windows-2025) / shard-5",
        "Test suite / Platform (windows-2025) / shard-6",
        "Test suite / Platform (windows-2025) / shard-7",
        "Test suite / Platform (windows-2025) / shard-8",
        "Test suite / Platform (macos-26) / shard-5",
        "Test suite / Platform (macos-26) / shard-6",
        "Test suite / Platform (macos-26) / shard-7",
        "Test suite / Platform (macos-26) / shard-8",
      ],
      skip: [
        "Analyze actions",
        "Analyze python",
        "Analyze javascript-typescript",
        "Analyze java-kotlin",
        "Analyze ${{ matrix.language }}",
        "CAD feature decoding session",
        "Test suite / Platform (windows-2025) / shard-5",
        "Test suite / Platform (windows-2025) / shard-6",
        "Test suite / Platform (windows-2025) / shard-7",
        "Test suite / Platform (windows-2025) / shard-8",
        "Test suite / Platform (macos-26) / shard-5",
        "Test suite / Platform (macos-26) / shard-6",
        "Test suite / Platform (macos-26) / shard-7",
        "Test suite / Platform (macos-26) / shard-8",
      ],
    });
    if (Research) {
      for (const [PathName, Spec] of Workflows) {
        const Deferred = [...Spec.required, ...(Spec.optional ?? [])];
        Spec.required =
          PathName === QueuePath
            ? [
                QueueGate,
                "Queue workload admission",
                "Decoding research checks",
              ]
            : ["PythonQuality.yml", "PythonSteering.yml"].some(
                  (FileName) => PathName === WorkflowRoot + FileName,
                )
              ? Spec.required
              : [];
        Spec.optional = Deferred;
        Spec.skip = Deferred.filter(
          (CheckName) => !Spec.required.includes(CheckName),
        );
      }
      Workflows.get(QueuePath).skipMatching = [ShardJobs];
      const MatrixSkips = [
        "Analyze ${{ matrix.language }}",
        "Test suite / Shard (${{ matrix.shard }})",
        "Test suite / Platform (windows-2025) / ${{ matrix.group }}",
        "Test suite / Platform (macos-26) / ${{ matrix.group }}",
      ];
      Workflows.get(QueuePath).skip.push(...MatrixSkips);
      Workflows.get(QueuePath).optional.push(...MatrixSkips);
    } else {
      Workflows.get(QueuePath).optional.push("Decoding research checks");
      Workflows.get(QueuePath).skip.push("Decoding research checks");
    }
    return Workflows;
  }

  Workflows.set(WorkflowRoot + "CodeqlPullRequest.yml", {
    event: Event,
    required: ["Select PR CodeQL scope", "PR CodeQL result"],
    optional: [
      "PR CodeQL analysis (actions)",
      "PR CodeQL analysis (csharp)",
      "PR CodeQL analysis (java-kotlin)",
      "PR CodeQL analysis (javascript-typescript)",
      "PR CodeQL analysis (python)",
      "PR CodeQL analysis (${{ matrix.language }})",
      "Publish PR CodeQL (actions)",
      "Publish PR CodeQL (csharp)",
      "Publish PR CodeQL (java-kotlin)",
      "Publish PR CodeQL (javascript-typescript)",
      "Publish PR CodeQL (python)",
      "Publish PR CodeQL (${{ matrix.language }})",
    ],
    skip: [
      "PR CodeQL analysis (actions)",
      "PR CodeQL analysis (csharp)",
      "PR CodeQL analysis (java-kotlin)",
      "PR CodeQL analysis (javascript-typescript)",
      "PR CodeQL analysis (python)",
      "PR CodeQL analysis (${{ matrix.language }})",
      "Publish PR CodeQL (actions)",
      "Publish PR CodeQL (csharp)",
      "Publish PR CodeQL (java-kotlin)",
      "Publish PR CodeQL (javascript-typescript)",
      "Publish PR CodeQL (python)",
      "Publish PR CodeQL (${{ matrix.language }})",
    ],
  });

  const QueueDeferred = [
    ...QueueJobs,
    "Decoding research checks",
    "Test suite / Platform (windows-2025) / shard-5",
    "Test suite / Platform (windows-2025) / shard-6",
    "Test suite / Platform (windows-2025) / shard-7",
    "Test suite / Platform (windows-2025) / shard-8",
    "Test suite / Platform (macos-26) / shard-5",
    "Test suite / Platform (macos-26) / shard-6",
    "Test suite / Platform (macos-26) / shard-7",
    "Test suite / Platform (macos-26) / shard-8",
    "CAD feature decoding session",
    "Analyze ${{ matrix.language }}",
    "Test suite / Shard (${{ matrix.shard }})",
    "Test suite / Platform (windows-2025) / ${{ matrix.group }}",
    "Test suite / Platform (macos-26) / ${{ matrix.group }}",
  ];
  Workflows.set(QueuePath, {
    event: Event,
    required: [QueueGate],
    optional: QueueDeferred,
    skip: QueueDeferred,
  });
  Workflows.set(WorkflowRoot + "ReleaseBuild.yml", {
    event: Event,
    required: ["Build and verify release artifacts"],
  });
  for (const [File, Name] of Object.entries(TargetChecks))
    Workflows.set(WorkflowRoot + File, {
      event: "pull_request_target",
      required: [Name],
    });

  const FirstTime = ["Label first-time contributors"];
  Workflows.set(WorkflowRoot + "PullRequestFirstTimeContributor.yml", {
    event: "pull_request_target",
    required: Opened ? FirstTime : [],
    optional: FirstTime,
  });
  if (IncludeAgg)
    Workflows.set(WorkflowPath, {
      event: "pull_request_target",
      required: ["CI Agg"],
    });
  return Workflows;
}

module.exports = { CiWorkflows, WorkflowPath };
