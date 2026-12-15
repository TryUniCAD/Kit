const fs = require("node:fs");
const path = require("node:path");
const { spawnSync } = require("node:child_process");
const dir = __dirname,
  base = JSON.parse(
    fs.readFileSync(path.join(dir, "TransitionFixture.json"), "utf8"),
  );
const cases = [
  ["exact", { forbidScope: true }, true],
  ["unchanged workflow", { candidate: base.accepted }, true],
  ["wrong repo", { owner: "Other" }],
  ["wrong head repo", { headRepo: "Other/Kit" }],
  ["wrong head ref", { liveRef: "other" }],
  ["wrong base ref", { baseRef: "other" }],
  [
    "stale target 6131",
    {
      eventHead: "6131c21f57335cac1c7cbde061d085ebce312182",
      liveHead: "6131c21f57335cac1c7cbde061d085ebce312182",
      parents: [base.base, "6131c21f57335cac1c7cbde061d085ebce312182"],
    },
  ],
  [
    "tampered target 547",
    {
      eventHead: "5472526141539535a26fd1fa86499efd92f70c1e",
      liveHead: "5472526141539535a26fd1fa86499efd92f70c1e",
      parents: [base.base, "5472526141539535a26fd1fa86499efd92f70c1e"],
    },
  ],
  ["wrong pr", { number: 602 }],
  ["event head", { eventHead: "f".repeat(40) }],
  ["event base", { eventBase: "f".repeat(40) }],
  ["live head", { liveHead: "f".repeat(40) }],
  ["live base", { liveBase: "f".repeat(40) }],
  ["accepted workflow", { accepted: "f".repeat(40) }],
  ["candidate workflow", { candidate: "f".repeat(40) }],
  ["wrong merge object", { badMergeSha: true }],
  ["merge parents", { parents: ["f".repeat(40), base.head] }],
  ["parent order", { parents: [base.head, base.base] }],
  ["default branch", { defaultSha: "f".repeat(40) }],
  ["protected base object", { badObject: true }],
  ["protected candidate object", { badCandidate: true }],
  ["changed queue candidate", { badQueue: true }],
  ["changed reader candidate", { badReader: true }],
  ["mismatched tree object", { badTreeSha: true }],
  ["truncated tree", { truncated: true }],
  ["missing tree", { missing: true }],
  ["api commit", { apiError: "commit" }],
  ["api content", { apiError: "content" }],
  ["api pull", { apiError: "pull" }],
  ["api tree", { apiError: "tree" }],
  ["final head mutation", { mutateHead: true }],
  ["final default mutation", { mutateDefault: true }],
];
for (const [name, mutate, accept = false] of cases) {
  const result = spawnSync(
    process.execPath,
    [path.join(dir, "RunTransition.cjs")],
    {
      encoding: "utf8",
      timeout: 30000,
      input: JSON.stringify({ ...base, ...mutate }),
    },
  );
  const ok = accept
    ? result.status === 0 && result.stdout === "accepted\n"
    : result.status === 2 && result.stderr === "rejected\n";
  if (!ok) {
    console.error(name, result.status, result.stdout, result.stderr);
    process.exitCode = 1;
    break;
  }
  console.log(name + ": " + (accept ? "accepted" : "rejected"));
}
const refusedPath = spawnSync(
  process.execPath,
  [
    path.join(dir, "RunTransition.cjs"),
    path.join(dir, "TransitionFixture.json"),
  ],
  { encoding: "utf8", timeout: 30000, input: JSON.stringify(base) },
);
if (
  refusedPath.status === 0 ||
  !refusedPath.stderr.includes("fixture JSON must arrive on stdin")
)
  throw Error("filesystem fixture argument was not refused");
console.log("filesystem fixture argument: rejected");
