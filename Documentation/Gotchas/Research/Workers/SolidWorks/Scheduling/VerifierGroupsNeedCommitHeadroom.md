# A recipe group can fit authoring but never fit fresh verification

## Expectation

A catalogue group admitted for authoring should eventually enter its independent verification phase under the same resource scheduler.

## Observed behavior

The short-path public sample at `4d79810e3333fe0b1af69daad456ff0e9a176a89` completed all three four-case author groups. Their planned verifier rosters were 38, 40 and 40 documents including the control. These round to the existing 64-file resource bucket: 10 GiB initial commit estimate plus 2 GiB reserved headroom. Available Windows commit was only about 10.4 GiB, although physical RAM was less constrained. All verifiers waited with no owned process running. The first attempt failed after 114.081 seconds with 103 commit-limited samples. Repeating the whole capture cannot change that arithmetic.

## Workaround

Treat the requested recipe group size as an upper bound. Before authoring, partition using the existing startup estimates and current physical/commit availability so every verifier can fit alone. Keep the 2 GiB reserve and recheck actual headroom at every native launch. Record the initial plan, resulting document counts and complete command timeline. Smaller groups pay more startup cost and need matched timing; fitting alone does not establish optimal concurrency or qualification. Never assume a requested pagefile change was applied.
