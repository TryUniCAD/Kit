const path = require("node:path");
const { execFileSync } = require("node:child_process");

function ReadPlanDecision(root, scripts, mode, score) {
  return JSON.parse(
    execFileSync(
      process.platform === "win32" ? "python.exe" : "python3",
      [
        "-P",
        "-c",
        "import json,sys;from Approval.ReadDecision import ReadDecision;c=json.load(open('ReviewInput/Context.json'));c.update(settings={'BlockingPriorities':['P1','P2'],'MinimumScore':4},approval_gate={'passed':True});c['review_runtime']['review_mode']=sys.argv[1];print(json.dumps(ReadDecision({'complete':True,'scope_matches':False,'score':int(sys.argv[2]),'findings':[]},c)))",
        mode,
        String(score),
      ],
      {
        cwd: root,
        encoding: "utf8",
        env: { ...process.env, PYTHONPATH: path.dirname(scripts) },
      },
    ),
  );
}

module.exports = { ReadPlanDecision };
