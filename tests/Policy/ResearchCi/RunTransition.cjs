const fs = require("node:fs");
const {
  CheckPrCodeql,
} = require("../../../.github/scripts/Research/CheckPrCodeql.cjs");
if (process.argv.length !== 2) throw Error("fixture JSON must arrive on stdin");
const f = JSON.parse(fs.readFileSync(0, "utf8"));
let defaultReads = 0,
  pullReads = 0,
  treeReads = 0,
  rootReads = 0;
const github = {
  rest: {
    repos: {
      getCommit: async ({ ref }) => {
        if (f.apiError === "commit") throw Error("fixture API failure");
        if (ref === "main") {
          defaultReads++;
          return {
            data: {
              sha:
                f.mutateDefault && defaultReads > 1
                  ? "c".repeat(40)
                  : f.defaultSha || f.base,
            },
          };
        }
        if (ref === f.merge)
          return {
            data: {
              sha: f.badMergeSha ? "f".repeat(40) : ref,
              commit: { tree: { sha: f.mergeRoot } },
              parents: (f.parents || [f.base, f.head]).map((sha) => ({ sha })),
            },
          };
        if (ref === f.base)
          return { data: { sha: ref, commit: { tree: { sha: f.root } } } };
        throw Error("unexpected commit request");
      },
      getContent: async ({ path, ref }) => {
        if (f.apiError === "content") throw Error("fixture API failure");
        if (path === ".github/workflows/CodeqlPullRequest.yml")
          return {
            data: {
              sha: ref === (f.defaultSha || f.base) ? f.accepted : f.candidate,
            },
          };
        if (
          path === ".github/CodeqlDecoding.json" ||
          path === ".github/DecodingResearch.json"
        ) {
          if (f.forbidScope) throw Error("transition must not select a skip");
          const policy =
            path === ".github/CodeqlDecoding.json"
              ? f.policy
              : require("../../../.github/DecodingResearch.json");
          return {
            data: {
              content: Buffer.from(JSON.stringify(policy)).toString("base64"),
            },
          };
        }
        throw Error("unexpected content request");
      },
      compareCommits: async () => ({
        data: {
          status: "ahead",
          merge_base_commit: { sha: f.base },
          files: [{ filename: "src/repair.py" }],
        },
      }),
    },
    pulls: {
      get: async () => {
        pullReads++;
        if (f.apiError === "pull") throw Error("fixture API failure");
        return {
          data: {
            state: "open",
            head: {
              sha:
                f.mutateHead && pullReads > 1
                  ? "d".repeat(40)
                  : f.liveHead || f.head,
              ref: f.liveRef || "codex/consolidate-capture-operations",
              repo: { full_name: f.headRepo || "TryUniCAD/Kit" },
            },
            base: {
              sha: f.liveBase || f.base,
              ref: f.baseRef || "main",
              repo: { full_name: "TryUniCAD/Kit" },
            },
          },
        };
      },
    },
    git: {
      getTree: async ({ tree_sha }) => {
        treeReads++;
        if (tree_sha === f.root || tree_sha === f.mergeRoot) rootReads++;
        if (f.apiError === "tree") throw Error("fixture API failure");
        const rows = JSON.parse(JSON.stringify(f.trees[tree_sha] || []));
        if (f.missing && treeReads === 1) rows.length = 0;
        if (f.badQueue && tree_sha === "3".repeat(40))
          rows.find((entry) => entry.path === "MergeQueue.yml").sha =
            "e".repeat(40);
        if (f.badReader && tree_sha === "8".repeat(40))
          rows.find((entry) => entry.path === "ReadSource.py").sha = "e".repeat(
            40,
          );
        if (
          ((f.badObject && treeReads === 1) ||
            (f.badCandidate && tree_sha === f.mergeRoot && rootReads === 2)) &&
          rows.length
        )
          rows[0].sha = "e".repeat(40);
        return {
          data: {
            sha: f.badTreeSha && treeReads === 1 ? "f".repeat(40) : tree_sha,
            tree: rows,
            truncated: Boolean(f.truncated && treeReads === 1),
          },
        };
      },
    },
  },
};
const context = {
  repo: { owner: f.owner || "TryUniCAD", repo: f.repo || "Kit" },
  eventName: "pull_request",
  payload: {
    repository: { default_branch: "main" },
    pull_request: {
      number: f.number || 601,
      base: { sha: f.eventBase || f.base },
      head: { sha: f.eventHead || f.head },
    },
  },
};
CheckPrCodeql(github, context, f.merge)
  .then((result) => {
    if (result !== false) throw Error("unexpected research exemption");
    process.stdout.write("accepted\n");
  })
  .catch(() => {
    process.stderr.write("rejected\n");
    process.exitCode = 2;
  });
