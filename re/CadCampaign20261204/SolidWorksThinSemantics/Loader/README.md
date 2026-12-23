# SOLIDWORKS thin extrusion: closed research graph

This packet closes the complete typed MO19000 resolved graph for the campaign's 40 existing thin extrusion archives. Each graph was read twice from unchanged native bytes. The research reader then derived wall geometry from the actual open line, owned live dimensions, thin mode and support frame. All 760 native comparisons agree. Every configured atom/output-body relationship and all six directed face rings match.

This is research evidence. The SDK has no complete neutral thin-wall feature projection yet. Zero features are qualified as fully decoded, no writer or native output acceptance is established, and the 40 discovery files do not become holdouts.

## Evidence

- [Closure](Evidence/Closure.json): all 40 file hashes, complete graph fingerprints, typed source spans, independent API comparisons and exact geometry checks
- [Summary](Evidence/Summary.json): counts, source hashes and unresolved boundaries
- [Binary inventory](Evidence/BinaryInventory.json): installed binary identity, exported names, RTTI and serializer RVAs; no vendor executable or listing
- [Field grammar](FieldGrammar.md): matching-build member ownership and typed cursor
- [Production contract](ProductionContract.md): proposed promotion paths and remaining proof
- [Register](Register.json): bounded child remains In Progress; root owns central status synchronization

The accepted source base is `de83a5cbcc75cc50dd616277f75a8352d0ae7c5b`. Its 4,764-file source snapshot has only the previously verified line-roster repair overlaid. [The existing pins](../RosterRepair/ReaderPins.json) bind that source. `Closure.json` seals all seven local reader programs before and after the batch. The private archive roster and healthy before/after controls remain bound to the existing native truth hash `237fbc4e1e10b0912c81e8546eb4a8f438efa61c0d1af1e18542fcdd21049bde`.

## Reproduction

Use an unused output directory and the frozen reader source, not a changing worktree:

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksThinSemantics/Loader/VerifyThinClosure.py \
  --reader-root /private/tmp/KitThinRosterRepairPinned20261204 \
  --evidence-root /private/tmp/KitSwResume20261204 \
  --output /private/tmp/NEWThinClosure \
  --workers 4
```

`ThinLayouts.py` extends a local context only. `ReadThinGraph.py` preserves inherited object/class maps, exact schema admission, the complete root roster, source positions and end-of-stream checks. `ThinProfileProof.py` binds the actual three constraints and external Origin reference. `ThinClosureMetrics.py` resolves D1, D5 and D6 through their actual owners and checks the configured body before generating an independent prism.

`InspectControlRoster.py` retains exploratory raw control comparisons. `ProbeClosedGraph.py` records the earlier closure investigation. These tools do not change production guards or emit native CAD files.

## Results and limitations

There are 32 opposite-direction walls, four one-direction walls and four midplane walls. The four basis-yz profiles have a vertical relation and local +y line; the remaining 36 have a horizontal relation and local +x line. Actual support frames, not filenames, determine world geometry. Reversed axial depth is independent of wall side.

D6's live parameter agrees with `GetWallThickness(false)` in every archive. Eight depth/thickness edits retain a zero display cache while the live/API value is 0.001 m. D6 is absent from the feature's enumerated display dimensions; no D6 driven-state or activity claim follows from that absence. Neither D6 activity nor an isolated D6 edit was tested. Cap-end thickness also varies between zero and 0.001 m while CapEnds is off. Preserve these source values.

The first bounded unwind scan ended before the ThinSpec load continuation. Following the direct branch graph corrected that truncation. No store/load asymmetry is asserted. The final traversal visited 202 instructions with no unresolved external branch inside its bounded domain. Vendor instructions and private listings remain on the PC, outside all checkouts.

## Read-only binary tooling

[Tools](Tools) contains independently authored scripts used for matching-build inspection. `InspectPe.py` uses the repository's `re/tooling/ghidra/Exports.py` and `Pemap.py` sources. `PrepareIsolatedCapstone.py` verifies the official Capstone 5.0.6 wheel hash and extracts it only into a private temporary directory. The pinned project environment and vendor installation are unchanged. The field walkers write raw listings only to the private PC temporary directory. Do not copy those outputs into this packet.

REA 6.7.0 host/capability discovery was available, but no configured local analysis engine was installed. Lightweight PE/RTTI inspection and isolated Capstone completed the bounded loader work without model execution, provider setup, CAD calls or debugger attachment. Old addresses from another binary hash were not reused.
