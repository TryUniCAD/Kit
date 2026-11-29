# CodeQL module names require member access

Audit [46208802809](https://github.com/TryUniCAD/Kit/actions/runs/46208802809/job/141180222611) retained Python findings after concrete path and command validation was added.
The new model rows used dotted type roots such as `Security.ResolveInput`.
CodeQL interprets dotted type names as class-instance references rather than nested module imports.

Use the top-level module root and explicit member steps, for example `Security` with `Member[ResolveInput].Member[ResolveInput].ReturnValue`.
Apply lexical containment before filesystem resolution and retain canonical containment afterward.
Passing process probes does not establish that CodeQL resolved the intended model; rerun its real analysis.

See [module imports](https://codeql.github.com/docs/codeql-language-guides/using-api-graphs-in-python/#module-imports) and [custom model types](https://codeql.github.com/docs/codeql-language-guides/customizing-library-models-for-python/#types).
