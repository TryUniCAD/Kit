const { execFileSync } = require('node:child_process');
const { PullMergeRef } = require('../../.github/scripts/CiReports.cjs');
const Read = (Route) => ({data: JSON.parse(execFileSync('gh', ['api', Route], {encoding:'utf8'}))});
const Pull = Read('repos/TryUniCAD/Kit/pulls/516').data;
const Before = Pull.base.sha;
const Github = {rest:{pulls:{get:async()=>({data:Pull})},git:{getRef:async()=>Read(`repos/TryUniCAD/Kit/git/ref/heads/${Pull.base.ref}`),getCommit:async({commit_sha})=>Read(`repos/TryUniCAD/Kit/git/commits/${commit_sha}`)},repos:{compareCommits:async({base,head})=>Read(`repos/TryUniCAD/Kit/compare/${base}...${head}`)}}};
PullMergeRef(Github,{repo:{owner:'TryUniCAD',repo:'Kit'},eventName:'pull_request_target',payload:{pull_request:Pull}}).then(Merge=>{if(!Merge)throw new Error('Merge not verified');process.stdout.write(JSON.stringify({Before,VerifiedBase:Pull.base.sha,Head:Pull.head.sha,Merge},null,2)+'\n')}).catch(Error=>{process.stderr.write(String(Error));process.exitCode=1});
