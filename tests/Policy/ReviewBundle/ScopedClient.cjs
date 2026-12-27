const assert = require("node:assert/strict");
const { spawn } = require("node:child_process");
const fs = require("node:fs");
const http = require("node:http");
const https = require("node:https");

const args = JSON.parse(fs.readFileSync(0, "utf8"));
const output = args[args.indexOf("--output-last-message") + 1];
const provider = args.findIndex((value) =>
  value.startsWith("model_providers.scoped="),
);
assert.ok(provider > 0);
assert.match(args[provider], /supports_websockets=false/);
assert.match(args[provider], /request_max_retries=0,stream_max_retries=0/);
assert.doesNotMatch(args[provider], /base_url/);
const report = {
  head: "a".repeat(40),
  base: "b".repeat(40),
  complete: true,
  scope_matches: true,
  score: 5,
  summary:
    "The changed handler checks write access before updating the record.",
  findings: [],
};

async function checkResponse(status) {
  const handshake = status === "handshake";
  let connections = 0;
  let requests = 0;
  const server = handshake ? https.createServer() : http.createServer();
  server.on("connection", () => connections++);
  server.on("request", async (request, response) => {
    requests++;
    assert.equal(request.method, "POST");
    assert.equal(request.url, "/v1/responses");
    const chunks = [];
    for await (const chunk of request) chunks.push(chunk);
    const body = JSON.parse(Buffer.concat(chunks).toString("utf8"));
    assert.equal(body.model, "gpt-6.1-terra");
    assert.ok(["low", "medium"].includes(body.reasoning.effort));
    assert.ok(
      args.includes(`model_reasoning_effort="${body.reasoning.effort}"`),
    );
    if (status === 503) {
      response.writeHead(status, { "Content-Type": "application/json" });
      response.end(
        JSON.stringify({
          error: {
            message: "fixture service unavailable",
            type: "server_error",
          },
        }),
      );
      return;
    }
    const item = {
      id: "msg_1",
      type: "message",
      role: "assistant",
      status: "completed",
      content: [
        { type: "output_text", text: JSON.stringify(report), annotations: [] },
      ],
    };
    const result = {
      id: "resp_1",
      object: "response",
      status: "completed",
      output: [item],
      usage: { input_tokens: 100, output_tokens: 50, total_tokens: 150 },
    };
    response.writeHead(status, { "Content-Type": "text/event-stream" });
    for (const event of [
      {
        type: "response.created",
        response: { ...result, status: "in_progress", output: [] },
      },
      { type: "response.output_item.added", output_index: 0, item },
      { type: "response.output_item.done", output_index: 0, item },
      { type: "response.completed", response: result },
    ])
      response.write(`data: ${JSON.stringify(event)}\n\n`);
    response.end();
  });
  await new Promise((resolve, reject) => {
    server.once("error", reject);
    server.listen(0, "127.0.0.1", resolve);
  });
  try {
    const command = [...args];
    command[provider] = command[provider].replace(
      "={",
      `={base_url="${handshake ? "https" : "http"}://127.0.0.1:${server.address().port}/v1",`,
    );
    const child = spawn("codex", command, { timeout: 30000 });
    let stdout = "";
    child.stdout.on("data", (chunk) => (stdout += chunk));
    child.stderr.resume();
    child.stdin.end(
      "Assess the fixture write path. Return the schema report.\n",
    );
    const exit = await new Promise((resolve, reject) => {
      child.once("error", reject);
      child.once("close", resolve);
    });
    assert.equal(connections, 1);
    assert.equal(requests, handshake ? 0 : 1);
    assert.notEqual(exit, null);
    const events = stdout.trim().split("\n").map(JSON.parse);
    assert.equal(
      events.filter((event) => event.type === "turn.started").length,
      1,
    );
    if (status !== 200) {
      assert.notEqual(exit, 0);
      assert.ok(events.some((event) => event.type === "turn.failed"));
      assert.ok(!fs.existsSync(output) || fs.statSync(output).size === 0);
    } else {
      assert.equal(exit, 0);
      assert.ok(events.some((event) => event.type === "turn.completed"));
      assert.deepEqual(JSON.parse(fs.readFileSync(output)), report);
    }
  } finally {
    server.closeAllConnections();
    await new Promise((resolve) => server.close(resolve));
  }
}

checkResponse("handshake")
  .then(() => checkResponse(503))
  .then(() => checkResponse(200))
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
