const fs = require("node:fs");
const http = require("node:http");
const os = require("node:os");
const path = require("node:path");
const assert = require("node:assert/strict");
const { spawn } = require("node:child_process");

module.exports = async function ScopedHttp(binary, catalog, schema) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "KitScopedHttp-"));
  const auth = path.join(root, "Auth");
  fs.mkdirSync(auth);
  const part = (value) =>
    Buffer.from(JSON.stringify(value)).toString("base64url");
  const token =
    part({ alg: "none" }) +
    "." +
    part({
      sub: "fixture",
      exp: Math.floor(Date.now() / 1000) + 86400,
      "https://api.openai.com/auth": {
        chatgpt_account_id: "fixture-account",
        chatgpt_plan_type: "plus",
      },
    }) +
    ".fixture";
  const secret = "fixture-http-secret-marker";
  fs.writeFileSync(
    path.join(auth, "auth.json"),
    JSON.stringify({
      auth_mode: "chatgpt",
      tokens: {
        id_token: token,
        access_token: token,
        refresh_token: secret,
        account_id: "fixture-account",
      },
      last_refresh: new Date().toISOString(),
    }),
  );
  let requests = 0,
    upgrades = 0,
    failure = false;
  const server = http.createServer((req, res) => {
    if (req.url.startsWith("/backend-api/wham/accounts/check")) {
      res.writeHead(200, { "content-type": "application/json" });
      res.end(
        JSON.stringify({
          accounts: [
            {
              id: "fixture-account",
              workspace_backend_origin: "https://chatgpt.com",
              account_routing_override: "NO_CONSTRAINT",
            },
          ],
        }),
      );
      return;
    }
    if (req.url.startsWith("/backend-api/wham/config/bundle")) {
      res.writeHead(200, { "content-type": "application/json" });
      res.end("{}");
      return;
    }
    if (req.method === "POST" && req.url === "/backend-api/codex/responses") {
      requests++;
      req.resume();
      req.on("end", () => {
        if (failure) {
          res.writeHead(400, { "content-type": "application/json" });
          res.end(
            JSON.stringify({
              error: { code: "fixture_rejection", message: secret },
            }),
          );
          return;
        }
        const report = {
          head: "a".repeat(40),
          base: "b".repeat(40),
          complete: false,
          scope_matches: false,
          score: 3,
          summary: "synthetic fixture only",
          findings: [],
        };
        const item = {
          id: "fixture_message",
          type: "message",
          role: "assistant",
          status: "completed",
          content: [
            {
              type: "output_text",
              text: JSON.stringify(report),
              annotations: [],
            },
          ],
        };
        const result = {
          id: "fixture_response",
          object: "response",
          status: "completed",
          output: [item],
          usage: { input_tokens: 100, output_tokens: 10, total_tokens: 110 },
        };
        res.writeHead(200, { "content-type": "text/event-stream" });
        for (const event of [
          {
            type: "response.created",
            response: { ...result, status: "in_progress", output: [] },
          },
          { type: "response.output_item.added", output_index: 0, item },
          { type: "response.output_item.done", output_index: 0, item },
          { type: "response.completed", response: result },
        ])
          res.write("data: " + JSON.stringify(event) + "\n\n");
        res.end();
      });
      return;
    }
    res.writeHead(400);
    res.end();
  });
  server.on("upgrade", (_req, socket) => {
    upgrades++;
    socket.end(
      "HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\nConnection: close\r\n\r\n",
    );
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  try {
    const port = server.address().port;
    for (failure of [false, true]) {
      requests = 0;
      upgrades = 0;
      const report = path.join(root, "Report.json");
      fs.rmSync(report, { force: true });
      const args = [
        "exec",
        "--model",
        "gpt-6.1-terra",
        "-c",
        'model_reasoning_effort="low"',
        "-c",
        'service_tier="default"',
        "-c",
        "features.rollout_budget={enabled=true,enforce_limit=true,limit_tokens=900000,sampling_token_weight=5.0,prefill_token_weight=1.0,reminder_at_context_start=true,reminder_at_remaining_tokens=[180000]}",
        "-c",
        'mcp_servers.review_source.command="node"',
        "-c",
        'mcp_servers.review_source.args=["/fixture/reader","/fixture/source","/fixture/receipt","' +
          "a".repeat(64) +
          '"]',
        "-c",
        'mcp_servers.review_source.enabled_tools=["inventory","read","search","references"]',
        "-c",
        "mcp_servers.review_source.enabled=false",
        "-c",
        "mcp_servers.review_source.required=false",
        "-c",
        'model_provider="scoped"',
        "-c",
        `model_providers.scoped={name="OpenAI",requires_openai_auth=true,wire_api="responses",request_max_retries=0,stream_max_retries=0,supports_websockets=false,base_url="http://127.0.0.1:${port}/backend-api/codex"}`,
        "-c",
        `chatgpt_base_url="http://localhost:${port}/backend-api"`,
        "-c",
        "model_context_window=872000",
        "--disable",
        "context_management",
        "--disable",
        "token_budget",
        "--ignore-user-config",
        "--ignore-rules",
        "--json",
        "--skip-git-repo-check",
        "--sandbox",
        "read-only",
      ];
      for (const feature of [
        "shell_tool",
        "unified_exec",
        "apps",
        "plugins",
        "browser_use",
        "computer_use",
        "code_mode",
        "code_mode_host",
        "multi_agent",
        "multi_agent_v2",
        "view_image",
        "image_generation",
        "skill_search",
        "tool_suggest",
        "goals",
        "artifact",
        "sleep_tool",
        "hooks",
      ])
        args.push("--disable", feature);
      args.push(
        "-c",
        'web_search="disabled"',
        "-c",
        'cli_auth_credentials_store="file"',
        "-c",
        `model_catalog_json=${JSON.stringify(catalog)}`,
        "-c",
        "tool_output_token_limit=131072",
        "--output-schema",
        schema,
        "--output-last-message",
        report,
        "-",
      );
      const env = {
        SystemRoot: process.env.SystemRoot,
        PATH: process.env.PATH,
        CODEX_HOME: auth,
        HOME: root,
        USERPROFILE: root,
        TEMP: root,
        TMP: root,
        HTTP_PROXY: "http://127.0.0.1:1",
        HTTPS_PROXY: "http://127.0.0.1:1",
        ALL_PROXY: "http://127.0.0.1:1",
        NO_PROXY: "127.0.0.1,localhost",
      };
      const status = await new Promise((resolve, reject) => {
        const child = spawn(binary, args, {
          cwd: root,
          env,
          stdio: ["pipe", "pipe", "pipe"],
        });
        let stdout = "",
          stderr = "";
        child.stdout.on("data", (data) => (stdout += data));
        child.stderr.on("data", (data) => (stderr += data));
        const timer = setTimeout(() => child.kill(), 30000);
        child.on("error", reject);
        child.on("exit", (code) => {
          clearTimeout(timer);
          resolve({ code, stdout, stderr });
        });
        child.stdin.end("Assess fixture only.");
      });
      assert.equal(requests, 1);
      assert.equal(upgrades, 0);
      assert.equal(status.code, failure ? 1 : 0);
      if (failure) {
        assert.match(status.stdout, /"type":"turn.failed"/);
        assert.ok(!fs.existsSync(report) || fs.statSync(report).size === 0);
      } else {
        const raw = fs.readFileSync(report, "utf8");
        const data = JSON.parse(raw);
        assert.equal(data.scope_matches, false);
        assert.equal(data.complete, false);
        assert.equal(data.score, 3);
        assert.ok(!raw.includes(secret));
      }
    }
  } finally {
    await new Promise((resolve) => server.close(resolve));
    fs.rmSync(root, { recursive: true, force: true });
  }
};
if (require.main === module)
  module
    .exports(process.argv[2], process.argv[3], process.argv[4])
    .then(() => console.log("scoped HTTP process compatibility passed"))
    .catch(() => {
      console.error("scoped HTTP process compatibility failed");
      process.exitCode = 1;
    });
