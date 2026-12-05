const FileStore = require("node:fs");
const {
  CheckPrCodeql,
} = require("../../../.github/scripts/Research/CheckPrCodeql.cjs");
const CaseMode = process.argv[2];
const PolicySha = "d".repeat(40);
const MergeSha = "c".repeat(40);
const BaseSha = "b".repeat(40);
const HeadSha = "a".repeat(40);
const Policy = JSON.parse(
  FileStore.readFileSync(
    `${__dirname}/../../../.github/DecodingResearch.json`,
    "utf8",
  ),
);
const Context = {
  repo: { owner: "TryUniCAD", repo: "Kit" },
  payload: {
    repository: { default_branch: "main" },
    pull_request: { base: { sha: BaseSha }, head: { sha: HeadSha } },
  },
};
const Github = {
  rest: {
    repos: {
      async getCommit(Request) {
        if (Request.ref !== "main") throw new Error("Untrusted policy branch");
        return { data: { sha: PolicySha } };
      },
      async getContent(Request) {
        if (Request.path.endsWith("CodeqlPullRequest.yml")) {
          if (![PolicySha, MergeSha].includes(Request.ref))
            throw new Error("Wrong graph revision");
          if (CaseMode === "missing")
            throw Object.assign(new Error("Missing graph"), { status: 404 });
          return {
            data: {
              sha:
                CaseMode === "tampered" && Request.ref === MergeSha
                  ? "1".repeat(40)
                  : "2".repeat(40),
            },
          };
        }
        if (Request.ref !== PolicySha)
          throw new Error("Untrusted decoding policy");
        if (CaseMode === "denied")
          throw Object.assign(new Error("Policy unavailable"), { status: 403 });
        return {
          data: {
            content: Buffer.from(
              JSON.stringify(CaseMode === "invalid" ? { Version: 2 } : Policy),
            ).toString("base64"),
          },
        };
      },
      async compareCommits(Request) {
        if (Request.base !== BaseSha || Request.head !== HeadSha)
          throw new Error("Wrong scope comparison");
        return {
          data: {
            status: "ahead",
            merge_base_commit: { sha: BaseSha },
            files: [
              {
                filename:
                  CaseMode === "research"
                    ? "re/Decoding/Example.py"
                    : "src/Example.py",
                status: "modified",
              },
            ],
          },
        };
      },
    },
  },
};
CheckPrCodeql(Github, Context, MergeSha)
  .then((Research) => process.stdout.write(`research=${Research}\n`))
  .catch((Failure) => {
    process.stderr.write(Failure.message + "\n");
    process.exitCode = 1;
  });
