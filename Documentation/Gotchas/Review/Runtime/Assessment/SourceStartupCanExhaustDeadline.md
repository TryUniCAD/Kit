# Source startup can exhaust the shared deadline

The synthetic timeout process case expected the model child to launch before its 0.1-second deadline expired. A cold source-validator process can consume that same deadline first, correctly returning `TimeoutExpired` without launching a model attempt.

Keep the original deadline. The process check accepts zero attempts only for that explicit preflight timeout with unchanged ready usage and an incomplete nonapproving report. Every other outcome retains the exact attempt-count assertion. No production timeout or spending limit changes.

The observed cold retry retained one passing bundle case and failed the earlier unconditional attempt-count expectation. The corrected complete scoped-process check passed without changing the execution window.
