# Distinguish pointer publication from cleanup

Removing a rehearsal lock can fail after Active.json has been replaced. Treating every exception as a blocked switch led the caller to expect the old pointer while the new generation was active.

Keep the committed result separate from cleanup errors. On exit 3 inspect the candidate digest and active generation before retrying. The synthetic process exercise forced a cleanup failure and retained the committed outcome. Recheck both stage inventories around replacement and keep exclusive custody across those checks.
