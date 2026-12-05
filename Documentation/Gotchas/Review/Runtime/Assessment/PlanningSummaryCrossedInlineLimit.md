# Planning summaries crossed the legacy source limit

The complete planning input grew to 160342 bytes. The unchanged legacy collector refuses sources above 160000 bytes before context-budget reconstruction.
The pressure fixture therefore lost its complete baseline; the failure was not evidence that the limit should increase.

Two already-reviewed builder summaries now use the same compact display rows as the owning stack.
Their full original records remain in `re/CadCampaign20261204/Task.json#LinksDetails/StackBuilderRows`, with explicit Details references.
IDs, owners, agents, dependencies, scope, exits and accepted references remain unchanged. Other task values and native authorization are identical.
No content, limit, assertion or gate is removed. Real Git/collector/reconstruction pressure verification must pass again on the resulting source.

A later main integration raised `Links.json` to 160581 bytes and reproduced the same failure in [the reviewer compatibility job](https://github.com/TryUniCAD/Kit/actions/runs/47558697606/job/145794731741). The reviewer task now uses source references for duplicate display fields. Its exact previous summary is retained in `re/ReviewerSourceCompleteness20261205/Register.json#PlanningSummaryBeforeCiRepair`. The input is 159947 bytes; the source limit and pressure assertions remain unchanged.
