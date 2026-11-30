# Small source pages repeat cached model context

Expectation: source delivery cost scales only with the changed source bytes. Actual behavior: every model tool round trip also carries the prior conversation, including the cacheable policy prefix and previous source pages. A review with 45 on-demand read receipts accumulated 15.4 million cached input tokens and reached the $1 guard without approval.

Use larger bounded source pages within the runtime tool-output allowance. Continue to record every exact byte range and require complete gap-free coverage. Do not truncate source, trust hashes alone, or bypass the spending guard. [Observed run](https://github.com/TryUniCAD/Kit/actions/runs/46488308632).
