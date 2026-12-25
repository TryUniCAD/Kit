const Assert = require("node:assert/strict");
const { readFileSync: ReadFile } = require("node:fs");
const Payload = JSON.parse(ReadFile("Opening.json", "utf8"));
const context = {
  eventName: "pull_request_target",
  repo: { owner: "example", repo: "repository" },
  payload: { ...Payload, action: process.argv[2] },
};
const github = {
  rest: {
    repos: {
      getContent: async (Request) => {
        Assert.equal(Request.ref, Payload.repository.default_branch);
        Assert.equal(
          Request.path,
          ".agents/skills/standard-pr-practice/ReviewBot.json",
        );
        return {
          data: { type: "file", content: ReadFile(Request.path, "base64") },
        };
      },
    },
    actions: {
      createWorkflowDispatch: async (Request) => {
        Assert.equal(Request.ref, Payload.repository.default_branch);
        Assert.equal(Request.workflow_id, "AccountReview.yml");
        Assert.deepEqual(Object.keys(Request.inputs), ["opening"]);
        process.stdout.write(
          JSON.stringify({
            repository: Payload.repository,
            inputs: Request.inputs,
          }),
        );
      },
    },
  },
};
module.exports = { context, github };
