# Compare linear pattern relations with native truth

`sk-linear-pattern` stayed `partial` for any reader, because its relation field was always held. The check now
compares the relations.

## Behavior

For every reopened save, the inch variants included, `RegistryQualification.LinearPatternRelation` requires:

- the saved bytes are available, so no reported save is skipped
- the reader gives the same number of type 57 relations as SOLIDWORKS, and at least one
- each native relation matches exactly one decoded relation on the same two circles
- the decoded subtype is linear
- the decoded direction and both native centres have three components
- multiplier × step × direction equals the native distance between the two centres within 1e-7 mm in every component

Any difference keeps the field held with its reason, and the recipe stays `partial`. The same comparison is used in
structural replay. `sk-circular-pattern` and the independent sketches use the
[complete relation list](SketchStructureChecks.md) instead.

## Why the old expectation was wrong

The old hold said that the subtype and operands were not verified. Saved evidence now verifies them: in 16 of 16
retained saves the three native relations match the decoded ones. The spacing field was already qualified. The
recipe is qualified only if both fields pass.

## Evidence

Offline replay of the retained registry copy:

| Reader | `sk-linear-pattern` |
| --- | --- |
| Without decoded relations (`bdc3710858`) | `partial`: "reader carries 0 of 3 native pattern relations" |
| With decoded relations | `qualified`, 48 relations in all 16 training and validation saves |

With both changes, 194 recipes were replayed before and after. The reserved recipe and all revolve recipes were left out.
67 are qualified and 62 were before. None is worse.

One decoded value was changed at a time: a direction with two components, an empty direction, a third component of 0.5
and a step that is 0.0001 mm too long. The check held each one.

## Limits

- The recipe has one direction, a circle as seed and a fixed count of four. Other patterns are not covered.
- The saves are training evidence. This is not native acceptance.
- The [older pattern note](PatternEvidence.md) describes the hold that this replaces for the linear case.
