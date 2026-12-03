# Python path security preflight

Queue candidate `0c8018354fe48b91db07be2f2bec64027a91f90e` passed collection
but CodeQL rejected two path-injection flows in comparison discovery and
`KIT_RESEARCH_CHECKOUT` discovery.

Implicit comparison discovery now requires input folders within the working
directory. JSON sidecars are resolved within that boundary before reading,
including symlink targets. Run the command from a directory containing both
inputs. Explicit pattern selection retains the underlying comparator contract.

Environment-selected research checkouts must resolve within the working directory,
user home, installed checkout or operating system temporary directory. Traversal
and symlink escape are refused before probing checkout files. Use explicit
`--root` or saved trusted defaults for other checkout locations.

PR CI now runs the same local-threat CodeQL path-injection query and existing
finding classifier before queue enrollment. This preflight selects only the query
that failed; every maximal queue query and acceptance gate remains enabled.
Findings and SARIF evidence are retained. The early scan adds extraction time;
it does not establish native CAD acceptance.

[Failed candidate evidence](https://github.com/TryUniCAD/Kit/actions/runs/47204358769/job/144604396071).
Local CLI and phase verification passed 64 cases. The new path-refusal process
case plus CodeQL policy and phase compatibility passed 44 cases. Formatting and
planning freshness pass. The strict Zizmor audit passes after documenting the
scanner metadata read permissions. Current-head remote verification remains pending.
