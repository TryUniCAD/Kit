# Required platform suites need a historical path mapping

The platform selector expects every required pattern to match the shared collected roster. Its manual-audit fallback permits only explicitly mapped suites that are absent from the audited Git revision.

PR #247 added a required thin-revolve case without that mapping. An older audit then reached the default refusal before it could determine that the suite did not yet exist. The configured review at `f502b2cda89fc69736e48218c458461310da5a99` identified this regression.

Map the exact required pattern to the suite path. Preserve failure when that path exists but collects no cases, and permit historical absence only for manual audits. All four real workflow-shell scenarios passed. See [the repair and process receipt](../../../Changes/Ci/Testing/ThinHistoricalAudits.md).
