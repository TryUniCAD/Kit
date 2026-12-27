const FileStore = require("node:fs");
const FilePaths = require("node:path");
const {
  SelectResearch,
} = require("../../../.github/scripts/Research/SelectResearch.cjs");
const { SetPhase } = require("../../../.github/scripts/CiPhase.cjs");
const { CiWorkflows } = require("../../../.github/scripts/CiAllowlist.cjs");
const PrMode = process.argv[2].startsWith("pr-");
const CaseMode = process.argv[2].replace(/^pr-/, "");
const {
  IsResearchPr,
} = require("../../../.github/scripts/Research/SelectPrResearch.cjs");
const BaseSha = "b".repeat(40);
const HeadSha = "a".repeat(40);
const Policy = JSON.parse(
  FileStore.readFileSync(
    FilePaths.resolve(
      __dirname,
      PrMode
        ? "../../../.github/CodeqlDecoding.json"
        : "../../../.github/DecodingResearch.json",
    ),
    "utf8",
  ),
);
const Files = [
  {
    filename: "re/Decoding/Example.py",
    status: "modified",
    patch: "@@ -1 +1 @@\n-old\n+new",
  },
];
if (CaseMode === "runtime-data")
  Files[0].filename = "re/data/Layouts/Tags.json";
if (CaseMode === "manifest") Files[0].filename = "re/automation/Corpus.json";
if (CaseMode === "corpus")
  Files[0].filename = "re/solidworks/v2026/corpus/Body.SLDPRT";
if (CaseMode === "data-rename") {
  Files[0].filename = "re/Decoding/After.json";
  Files[0].previous_filename = "re/Decoding/Before.json";
  Files[0].status = "renamed";
}
if (CaseMode === "source-rename") {
  Files[0].filename = "re/Decoding/After.json";
  Files[0].previous_filename = "src/Before.py";
  Files[0].status = "renamed";
}
if (CaseMode === "unknown-rename") {
  Files[0].filename = "re/Decoding/After.json";
  Files[0].status = "renamed";
}
if (CaseMode === "hidden") Files[0].filename = "re/data/.config.json";
if (CaseMode === "mixed-data")
  Files.push({
    filename: "re/Decoding/After.json",
    status: "added",
    patch: "{}",
  });
if (CaseMode === "planning-tool")
  Files[0].filename = "re/automation/Planning/Build.py";
if (CaseMode === "planning-board")
  Files[0].filename = "re/automation/Planning/Board/Build.mjs";
if (CaseMode === "research-runtime")
  Files[0].filename = "re/automation/InferenceGrid/Runtime/Client.py";
if (CaseMode.startsWith("production"))
  Files[0].filename = "src/convert/formats/Fusion/EntityCodec/DecodeEntity.py";
if (CaseMode === "production-models")
  Files.push({
    filename: "src/interchange/Features/Move/MoveValues.py",
    status: "modified",
    patch: "@@ -1 +1 @@\n-old\n+new",
  });
if (CaseMode === "production-tests")
  Files.push({
    filename: "tests/Convert/Api/MoveNativeTests.py",
    status: "modified",
    patch: "@@ -1 +1 @@\n-old\n+new",
  });
if (CaseMode === "production-mixed")
  Files.push({
    filename: "src/convert/engine/EngineWriter.py",
    status: "modified",
    patch: "@@ -1 +1 @@\n-old\n+new",
  });
if (CaseMode === "production-rename")
  Files[0].previous_filename = "src/convert/engine/EngineWriter.py";
if (CaseMode === "production-emit")
  Files[0].filename = "src/convert/Formats/Fusion/DrawingCodec/EmitDrawing.py";
if (CaseMode === "production-pack")
  Files[0].filename =
    "src/convert/Formats/Fusion/DrawingCodec/Package/PackPayload.py";
if (CaseMode === "production-author")
  Files[0].filename = "src/convert/formats/Fusion/LinkAuthor/LinkRecords.py";
if (CaseMode === "mixed")
  Files.push({
    filename: "src/Example.py",
    status: "modified",
    patch: "@@ -1 +1 @@\n-old\n+new",
  });
if (CaseMode === "rename") Files[0].previous_filename = "src/Example.py";
if (CaseMode === "ci") Files[0].filename = ".github/workflows/MergeQueue.yml";
if (CaseMode === "writer")
  Files[0].filename = "re/Fusion/SavedCuboidWriter/Write.py";
if (CaseMode === "planning-code")
  Files[0].filename = "Documentation/Planning/Generated/Board.js";
if (CaseMode === "nested-writer") Files[0].filename = "re/Decoding/Writer.py";
if (CaseMode === "encoder") Files[0].filename = "re/Decoding/Encoder/Pack.py";
if (CaseMode === "writer-rename")
  Files[0].previous_filename = "re/Decoding/Writer.py";
if (CaseMode === "planning-only")
  Files[0].filename = "Documentation/Planning/Links.json";
if (CaseMode === "planning-view")
  Files[0].filename = "Documentation/Planning/Generated/Tasks.md";
if (CaseMode === "companions")
  Files.push({
    filename: "Documentation/Planning/Links.json",
    status: "modified",
    patch: "@@ -1 +1 @@\n-old\n+new",
  });
if (["binary", "corpus", "missing-patch", "binary-rename"].includes(CaseMode))
  delete Files[0].patch;
if (CaseMode === "binary") Files[0].filename = "re/Decoding/Example.f3d";
if (CaseMode === "binary-rename")
  Files[0].previous_filename = "re/Decoding/Example.f3d";
if (CaseMode === "large") while (Files.length < 300) Files.push(Files[0]);
if (CaseMode === "empty") Files.length = 0;
const Context = {
  eventName: PrMode || CaseMode === "pull" ? "pull_request" : "merge_group",
  sha: HeadSha,
  repo: { owner: "TryUniCAD", repo: "Kit" },
  payload: {
    merge_group: { base_sha: BaseSha, head_sha: HeadSha },
    pull_request: { base: { sha: BaseSha }, head: { sha: HeadSha } },
  },
};
const Github = {
  rest: {
    repos: {
      async getContent(Request) {
        if (Request.ref !== BaseSha)
          throw new Error("Untrusted policy revision");
        if (Request.path === ".github/CiPhases.json")
          return {
            data: { content: Buffer.from('{"Version":1}').toString("base64") },
          };
        if (CaseMode === "missing" || CaseMode === "denied")
          throw Object.assign(new Error("Policy unavailable"), {
            status: CaseMode === "missing" ? 404 : 403,
          });
        return {
          data: {
            content: Buffer.from(
              JSON.stringify(
                CaseMode === "invalid"
                  ? { Version: 2 }
                  : Request.path === ".github/DecodingResearch.json"
                    ? require("../../../.github/DecodingResearch.json")
                    : Policy,
              ),
            ).toString("base64"),
          },
        };
      },
      async compareCommits(Request) {
        if (Request.base !== BaseSha || Request.head !== HeadSha)
          throw new Error("Wrong comparison");
        return {
          data: {
            status: "ahead",
            merge_base_commit: {
              sha: CaseMode === "diverged" ? HeadSha : BaseSha,
            },
            files: Files,
          },
        };
      },
    },
  },
};
(async () => {
  const Scope = await SelectResearch(Github, Context);
  const Research = PrMode
    ? await IsResearchPr(Github, Context)
    : Scope !== "full";
  process.stdout.write(`scope=${Scope}\n`);
  process.stdout.write(`research=${Research}\n`);
  await SetPhase({
    github: Github,
    context: Context,
    core: {
      info() {},
      setOutput(OutputName, Value) {
        process.stdout.write(`${OutputName}=${Value}\n`);
      },
    },
  });
  const Workflows = CiWorkflows(false, false, false, Scope);
  const Queue = Workflows.get(".github/workflows/MergeQueue.yml");
  const PullWorkflows = CiWorkflows(true);
  const PullCodeql = PullWorkflows.get(
    ".github/workflows/CodeqlPullRequest.yml",
  );
  if (
    !PullCodeql.required.includes("PR CodeQL result") ||
    !PullCodeql.required.includes("Select PR CodeQL scope") ||
    Queue.required.some((CheckName) => CheckName.startsWith("Analyze ")) ||
    !Queue.skip.includes("Analyze ${{ matrix.language }}")
  )
    throw new Error("CodeQL must gate PRs and skip duplicate queue analysis");
  if (
    Scope !== "full" &&
    (!Queue.required.includes("Decoding research checks") ||
      Queue.skip.includes("Merge queue acceptance") ||
      Queue.required.includes("Bandit") !== (Scope === "research") ||
      Queue.required.includes("Run the complete test suite") !==
        (Scope === "research") ||
      !Workflows.get(".github/workflows/PythonQuality.yml").required.includes(
        "Pyright",
      ) ||
      !Workflows.get(".github/workflows/PythonQuality.yml").required.includes(
        "Mypy",
      ) ||
      !Workflows.get(".github/workflows/PythonSteering.yml").required.includes(
        "Python steering",
      ))
  )
    throw new Error("Invalid research requirements");
  if (
    Scope === "full" &&
    (!Queue.required.includes("Bandit") ||
      !Queue.skip.includes("Decoding research checks"))
  )
    throw new Error("Full acceptance was weakened");
})().catch((Failure) => {
  process.stderr.write(Failure.message + "\n");
  process.exitCode = 1;
});
