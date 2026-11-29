const assert = require("node:assert/strict");
const { spawn } = require("node:child_process");

module.exports = async function (prefix) {
  const host = spawn(
    prefix[0],
    [...prefix.slice(1), "codex-code-mode-host", "--listen", "stdio"],
    { stdio: ["pipe", "pipe", "pipe"] },
  );
  const frames = [];
  let buffer = Buffer.alloc(0);
  let stderr = "";
  host.stderr.on("data", (chunk) => {
    stderr += chunk;
  });
  host.stdout.on("data", (chunk) => {
    buffer = Buffer.concat([buffer, chunk]);
    while (buffer.length >= 4 && buffer.length >= buffer.readUInt32LE(0) + 4) {
      const length = buffer.readUInt32LE(0);
      frames.push(JSON.parse(buffer.subarray(4, 4 + length)));
      buffer = buffer.subarray(4 + length);
    }
  });
  function send(message) {
    const bytes = Buffer.from(JSON.stringify(message));
    const size = Buffer.alloc(4);
    size.writeUInt32LE(bytes.length);
    host.stdin.write(Buffer.concat([size, bytes]));
  }
  async function receive(predicate) {
    const deadline = Date.now() + 15000;
    while (Date.now() < deadline) {
      const index = frames.findIndex(predicate);
      if (index >= 0) return frames.splice(index, 1)[0];
      if (host.exitCode !== null)
        throw new Error(`Code host exited: ${stderr}`);
      await new Promise((resolve) => setTimeout(resolve, 10));
    }
    throw new Error(`Code host timed out: ${stderr}`);
  }
  let sequence = 0;
  async function request(request) {
    const id = ++sequence;
    send({ type: "operation/request", id, request });
    const response = await receive(
      (message) => message.id === id && message.type === "operation/response",
    );
    assert.equal(response.result.status, "ok", JSON.stringify(response));
    return response.result.value;
  }
  async function execute(source, tools = []) {
    await request({
      method: "session/execute",
      sessionId: "boundary",
      request: {
        tool_call_id: `probe-${sequence}`,
        enabled_tools: tools,
        source,
        yield_time_ms: 1000,
        max_output_tokens: 4096,
      },
    });
    const response = await receive(
      (message) => message.type === "execute/initialResponse",
    );
    assert.equal(response.result.status, "ok", JSON.stringify(response));
    return response.result.value;
  }
  try {
    send({
      type: "connection/hello",
      supportedVersions: [1],
      requiredCapabilities: [],
      optionalCapabilities: [],
    });
    await receive((message) => message.type === "connection/ready");
    await request({ method: "session/open", sessionId: "boundary" });
    const globals = await execute(
      "text([typeof process, typeof require, typeof fetch, typeof XMLHttpRequest, typeof WebSocket, typeof Deno, typeof Bun]);",
    );
    assert.match(JSON.stringify(globals), /undefined/);
    assert.equal((JSON.stringify(globals).match(/undefined/g) || []).length, 7);
    const imported = await execute('await import("node:fs");');
    assert.match(JSON.stringify(imported), /unsupported import/i);
    const tools = [
      {
        name: "review_source_read",
        tool_name: { name: "read", namespace: "review_source" },
        description: "Read immutable source",
        kind: "function",
        input_schema: { type: "object" },
        output_schema: null,
      },
    ];
    const invoked = execute(
      'text(await tools.review_source_read({id:"fixture"}));',
      tools,
    );
    const delegated = await receive(
      (message) => message.type === "delegate/request",
    );
    assert.equal(delegated.request.invocation.tool_name.name, "read");
    assert.equal(
      delegated.request.invocation.tool_name.namespace,
      "review_source",
    );
    send({
      type: "delegate/response",
      id: delegated.id,
      result: {
        status: "ok",
        value: {
          type: "tool/result",
          result: { source: "immutable fixture bytes" },
        },
      },
    });
    assert.match(JSON.stringify(await invoked), /immutable fixture bytes/);
    assert.equal(
      (await request({ method: "session/shutdown", sessionId: "boundary" }))
        .type,
      "session/closed",
    );
  } finally {
    host.stdin.end();
    host.kill();
  }
};
