# Spreading Actions context loses its repository getter

Expected: spreading the Actions context into a new object retains repository identity.

Actual: [the toolkit Context class](https://github.com/actions/toolkit/blob/main/packages/github/src/context.ts) exposes `repo` through a prototype getter. Object spread copies own enumerable properties, so the copied context lacks `repo`. [PR499 CI aggregation](https://github.com/TryUniCAD/Kit/actions/runs/47538287148/job/145730564436) requested `/repos///contents/` and conservatively retained full analysis instead of classifying the complete decoding comparison.

Read `Context.repo` explicitly when adapting the context event. Retain the immutable accepted-policy revision, workflow-blob comparison and all applicable analysis/publication requirements. Ordinary object-literal fixtures do not reproduce the SDK getter behavior.
