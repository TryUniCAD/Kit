# Catalogue ready phase coordination

Catalogue staggered capture now records the next fresh verifier intent atomically after confirmed author exit and before releasing its resource lane. This closes the measured race in which another lighter author consumed the slot before the completed group's receipt hashing queued its verifier.

The catalogue-only scheduler offers a two-second priority window after owned exits. The oldest ready verifier gets an opportunity, with an author opportunity after two verifier admissions. Preparing intents expire after five seconds, cancellation removes abandoned intents, and the window expires instead of holding a role indefinitely. Every launch still passes the unchanged CPU, physical-memory, commit, startup and owned-exit checks. The two GiB reserve and peak-growth estimator are unchanged. Phased capture and the generic desktop scheduler keep their existing admission behavior.

Inspect `PhaseScheduling.jsonl` and `PhaseScheduling.json` beside native utilization receipts for announcements, readiness, grants, bounded priority waits and cancellations. These events coordinate readiness; they do not reserve additional memory or qualify a case.

Six real Windows controlled-Python process checks passed in 12.70 seconds for atomic handoff, cancellation, expiration, bounded verifier/author fairness, failed-verifier retry and changed-baseline recapture, without launching CAD. Confirmed failed verifier exit restores its next preparing intent. Re-authoring cancels its own stale verifier intent before admission. The later CD7 and CR1 observations below supply bounded native qualification and a matched-case reference. No throughput improvement is claimed. Reusable cross-chunk resource profiles and parked native prewarming are deferred; neither is implemented by this change.

The process fixtures now use narrow structural contracts instead of explicit unbounded types, resolve the direct base interpreter through a checked runtime attribute, and atomically publish peer readiness markers. All six process cases passed again in 13.95 seconds; strict Mypy, Pyright, Black and steering passed the four fixture modules. These CI repairs change no native scheduler or acceptance behavior.

Parent-owned CD7 exercised the runtime in combined source `afe218a4acfb8d41648e53cae29eb596457fc7af`: all 12 cases passed independent fresh native verification, all 12 decodes remained unresolved, and the programme correctly remained blocked. Complete wrapper time was 740.32137 seconds. Phase scheduling recorded four author and four verifier grants, seven bounded priority waits and no remaining intents. This proves that measured bounded native sample; the older 62-case catalogue timing is a different cohort, so it establishes no matched throughput improvement or general CAD acceptance.

The matched CR1 reference uses the same twelve case hashes, groups of three and fresh-process verification, with worker ceiling one.
Its complete command takes 840.1841254 seconds, versus CD7 ceiling eight at 740.32137 seconds.
CR1 source `e5f8533b83800f9ffaef38648a9c275c27f0fe58` adds diagnostic cleanup to CD7 source without changing reader semantics or healthy scheduling behavior.
Both samples qualify all twelve native cases and retain all 106 unresolved archives, blocked outcomes and zero supervisor failures.
The raw CD7 `WholeCommand.json` SHA-256 is `79df1bf96e31231d0514a55bf6c1477f9e12faeeea574edd9d09be4005cac99d`.
The raw CR1 `WholeCommand.json` SHA-256 is `bb7b138e28cd2be22e19d8cd8b98cdb79cb6ad4ee2f98b4ba519b75fafd335f3`.
Their retained utilization timelines include startup, retries and cleanup within complete command timing.
There is one observation per configuration. No isolated priority speedup, median, optimum or automatic default is established.
The bounded coordination task is complete; broader catalogue optimization, defaults and conversion qualification remain open.
