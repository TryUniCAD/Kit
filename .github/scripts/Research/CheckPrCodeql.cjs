const { IsResearchPr } = require("./SelectPrResearch.cjs");

// Limit this temporary transition to its reviewed pull request revision.
const Transition = Object.freeze({
  pull: 601,
  head: "5472526141539535a26fd1fa86499efd92f70c1d",
  headRef: "codex/consolidate-capture-operations",
  acceptedWorkflow: "b93a1bb8f213cb967b52ce32153b53d3971c82e5",
  candidateWorkflow: "d036869ab47cb45a81580d535614e9e4a387bb45",
  transitionObjects: {
    ".github/workflows/MergeQueue.yml": {
      accepted: "8d1e118a34d997b0e73c8f7f60b6fb809442cfc7",
      candidate: "7718cbdca9387c8497fe431e9080fd2bc620dac4",
    },
    ".github/scripts/Review/Input/ReadSource.py": {
      accepted: "6269a8e3cda0da7ea1f92c1a7a1382edce062447",
      candidate: "a20f3d0168c810312edfdeb3948657129685cc64",
    },
  },
  protectedObjects: {
    ".github/CodeQL": "ec710fd8e0a1a2a9418337acd7f296a3ce70969c",
    "tools/Security": "598b769487204d4a02e87dc274e0206ec8a73ad7",
    "re/automation/Planning/Board": "dd55baf3025c97d6c8c533ecde1934fbb10234d4",
    ".github/workflows/PullRequest.yml":
      "28b704030912abb5998512b12fdb11dd62188c78",
    ".github/scripts/CiReports.cjs": "73ad2aeb7a3fdf1ff66f5c89d6fdf4c21399545d",
    ".github/scripts/Research/SelectPrResearch.cjs":
      "3fe812b602e794a64d0c7965e3254d35db95f517",
    ".github/CiPhases.json": "a1c84977aacd2158f1e3bef9f2d31228312535d9",
    ".github/CodeqlDecoding.json": "80c6b356f1941d39f17afb3ccb1121841511a1d5",
    ".github/DecodingResearch.json": "f1cfdaa53852a5eb9e2a0108a6eb63f8b96b217b",
    ".github/scripts/CiAllowlist.cjs":
      "6d686d48bb2f5acf3e876bcb5862d978ed99ac4b",
    ".github/scripts/Research/IsDecodeScope.cjs":
      "7e5baf31ffd7f0ace9423452e11fc3a9138a4e81",
    ".github/scripts/Research/ReadPolicy.cjs":
      "7ab08fdd14816095d783accaa88b7526c9cf82b3",
    ".github/scripts/Research/SelectResearch.cjs":
      "a6642ac77169d0a6249558783efe6a5102ff92dc",
    ".github/scripts/CheckPullBase.cjs":
      "af0f6f5c2a4eacc5b919116621e7bae7ba02fa88",
    ".github/scripts/CheckBaseOrder.cjs":
      "3d8078677782e1df0281dbb7b40c41d1bf2d0b2b",
    ".github/scripts/CheckBaseSigner.cjs":
      "713799e83db3140441d92c95220a168ceddecfa6",
    ".github/scripts/ReadRepoVersion.cjs":
      "cc236761ab2216e64a8c5664acb2a4881d96bda5",
    ".github/scripts/IsRepoAdmin.cjs":
      "1094f4e2e24c7674c2358ad918737090d4ac6f73",
    ".github/scripts/ReadBaseVersion.cjs":
      "59d6786d4e732b575814241fade8060418dcace2",
  },
});

// Non-recursive tree reads refuse missing or truncated policy objects.
async function ObjectAt(Github, Repo, CommitSha, Path, Cache) {
  if (!Cache.has(CommitSha)) {
    const Commit = await Github.rest.repos.getCommit({
      ...Repo,
      ref: CommitSha,
    });
    if (Commit.data.sha !== CommitSha)
      throw new Error("Unmatched policy commit");
    Cache.set(CommitSha, {
      root: Commit.data.commit.tree.sha,
      trees: new Map(),
    });
  }
  const Snapshot = Cache.get(CommitSha);
  let Sha = Snapshot.root;
  const Parts = Path.split("/");
  for (let Index = 0; Index < Parts.length; Index++) {
    if (!Snapshot.trees.has(Sha)) {
      const Tree = await Github.rest.git.getTree({ ...Repo, tree_sha: Sha });
      if (Tree.data.sha !== Sha || Tree.data.truncated)
        throw new Error("Mismatched or truncated trusted policy tree");
      Snapshot.trees.set(Sha, Tree.data.tree);
    }
    const Entry = Snapshot.trees
      .get(Sha)
      .find((Item) => Item.path === Parts[Index]);
    if (!Entry || (Index < Parts.length - 1 && Entry.type !== "tree"))
      throw new Error("Missing trusted policy object");
    Sha = Entry.sha;
  }
  return Sha;
}

function MatchesPull(Pull, TrustedSha) {
  return (
    Pull?.state === "open" &&
    Pull.head?.sha === Transition.head &&
    Pull.head?.ref === Transition.headRef &&
    Pull.head?.repo?.full_name?.toLowerCase() === "tryunicad/kit" &&
    Pull.base?.sha === TrustedSha &&
    Pull.base?.ref === "main" &&
    Pull.base?.repo?.full_name?.toLowerCase() === "tryunicad/kit"
  );
}

async function CheckTransition(
  Github,
  Context,
  TrustedSha,
  MergeSha,
  Trusted,
  Proposed,
) {
  if (
    Context.repo.owner.toLowerCase() !== "tryunicad" ||
    Context.repo.repo.toLowerCase() !== "kit" ||
    Context.payload.repository?.default_branch !== "main" ||
    Context.payload.pull_request?.number !== Transition.pull ||
    Context.payload.pull_request?.head?.sha !== Transition.head ||
    Context.payload.pull_request?.base?.sha !== TrustedSha ||
    Trusted.data.sha !== Transition.acceptedWorkflow ||
    Proposed.data.sha !== Transition.candidateWorkflow
  )
    return false;
  const Live = await Github.rest.pulls.get({
    ...Context.repo,
    pull_number: Transition.pull,
  });
  if (!MatchesPull(Live.data, TrustedSha)) return false;
  const Merge = await Github.rest.repos.getCommit({
    ...Context.repo,
    ref: MergeSha,
  });
  if (
    Merge.data.sha !== MergeSha ||
    Merge.data.parents.length !== 2 ||
    Merge.data.parents[0].sha !== TrustedSha ||
    Merge.data.parents[1].sha !== Transition.head
  )
    return false;
  const Cache = new Map();
  for (const [Path, Expected] of Object.entries(Transition.protectedObjects)) {
    for (const Revision of [TrustedSha, MergeSha]) {
      if (
        (await ObjectAt(Github, Context.repo, Revision, Path, Cache)) !==
        Expected
      )
        return false;
    }
  }
  for (const [Path, Expected] of Object.entries(Transition.transitionObjects)) {
    if (
      (await ObjectAt(Github, Context.repo, TrustedSha, Path, Cache)) !==
        Expected.accepted ||
      (await ObjectAt(Github, Context.repo, MergeSha, Path, Cache)) !==
        Expected.candidate
    )
      return false;
  }
  const Latest = await Github.rest.pulls.get({
    ...Context.repo,
    pull_number: Transition.pull,
  });
  const Default = await Github.rest.repos.getCommit({
    ...Context.repo,
    ref: Context.payload.repository.default_branch,
  });
  return (
    MatchesPull(Latest.data, TrustedSha) && Default.data.sha === TrustedSha
  );
}

async function CheckPrCodeql(Github, Context, MergeSha) {
  if (!/^[0-9a-f]{40}$/.test(MergeSha ?? ""))
    throw new Error("CodeQL requires a verified current PR merge revision");
  const TrustedSha = (
    await Github.rest.repos.getCommit({
      ...Context.repo,
      ref: Context.payload.repository.default_branch,
    })
  ).data.sha;
  if (!/^[0-9a-f]{40}$/.test(TrustedSha ?? ""))
    throw new Error("Invalid trusted CodeQL policy revision");
  const [Trusted, Proposed] = await Promise.all(
    [TrustedSha, MergeSha].map((Ref) =>
      Github.rest.repos.getContent({
        ...Context.repo,
        path: ".github/workflows/CodeqlPullRequest.yml",
        ref: Ref,
      }),
    ),
  );
  if (!Trusted.data.sha || Trusted.data.sha !== Proposed.data.sha) {
    if (
      !(await CheckTransition(
        Github,
        Context,
        TrustedSha,
        MergeSha,
        Trusted,
        Proposed,
      ))
    )
      throw new Error(
        "CodeQL enforcement graph differs from accepted default-branch policy; trusted rollout is required",
      );
    return false;
  }
  return IsResearchPr(
    Github,
    { ...Context, repo: Context.repo, eventName: "pull_request" },
    TrustedSha,
  );
}

module.exports = { CheckPrCodeql };
