# Matching-build thin field grammar

## Binary and scope

The installed `sldmodu.dll` has 46,521,432 bytes, SHA-256 `2201734ebe0106efde5a93e306067b4b5e2fdb0ba70bf38ce9a59242b283cb99`, build 34.4.1.1011, image base `0x4b140000` and 45,848 exports. All addresses below are RVAs in this binary. They do not qualify another build.

The closed reader domain is MO19000 with the observed schema-1 classes. Whole-document reads use the original class/object maps; no byte offsets, independent subtree maps or guessed class fallback substitute for that graph.

## Thin owner

`moExtruThin_c` has primary vtable `0x1e04028`, primary RTTI locator `0x21eaf18` and slot-5 serializer `0x9d0570`. Its serializer calls the ordinary extrusion serializer at `0x9d0930`, then reads the owned ThinSpec pointer into `f868`. The optional `f860` collection uses a 16-bit count and three 32-bit values per row. All 40 observed collections are empty; nonempty semantics remain unqualified.

The four feature serialization slots at byte offsets 1000, 1016, 1208 and 1216 match ordinary `moExtrusion_c`: respectively `0x9e9940`, `0xefc4e0`, `0x10383a0` and `0x1039160`. This is a matching-build vtable observation, not permission to treat every thin behavior as ordinary extrusion.

## ThinSpec

`moThinSpec_c` has primary vtable `0x20bf1c8`, primary RTTI locator `0x22298f8` and slot-5 serializer `0x9e1f70`. Its runtime class reports object size `0x58` and schema `0x80000001`. The MO19000 load order is:

| Order | Member | Typed owner | Matching load site | Meaning / qualification                     |
| ----- | ------ | ----------- | ------------------ | ------------------------------------------- |
| 1     | f08    | Node        | 0x9e20e1           | first thickness display                     |
| 2     | f10    | Node        | 0x9e20ed           | second thickness display                    |
| 3     | f2c    | i32         | 0x9e20f9           | CapEnds; observed zero                      |
| 4     | f30    | f64         | 0x9e2106           | end-cap thickness; observed zero or 0.001 m |
| 5     | f38    | f64         | 0x9e2113           | unclassified; observed -2                   |
| 6     | f28    | i32         | 0x9e212f           | direction mode; observed 0, 1, 2            |
| 7     | f40    | i32         | 0x9e213c           | unclassified; observed zero                 |
| 8     | f48    | Node        | 0x9e21cd           | bend-radius display                         |
| 9     | f50    | i32         | 0x9e21d9           | add-bends flag; observed zero               |
| 10    | f54    | i32         | 0x9e2278           | unclassified; observed zero                 |

Named exports independently identify `f28` through `getDirection` (`0x144620`), `f2c` through `isCapEnds` (`0x149a80`), `f30` through `getEndThickness` (`0x2075a0`), `f48` through `getBendRadiusDim` (`0x1457a0`) and `f50` through `getAddBends` (`0x143970`).

Historical branches exist below versions `0x14c`, `0x153`, `0x1bd` and `0x1da`; the obsolete extra integer applies only from `0x1bd` through before `0x1c5`. This packet implements the observed modern load path only. It does not claim older-version coverage.

The primary unwind interval ends at `0x9e202d`. The load branch at `0x9e1f9f` targets `0x9e2028` and continues beyond that interval. The completed bounded direct traversal covers 202 instructions; the private listing hash is `b3677c8da3ec16b5dbff16f8be268ab883dcc22f35fae8314490aaf6f40d7e21`. The private analysis metadata hash is `57220fc2ed96bbfc6fce3b88e5eebd3ad9aa1eb832e2e1a8b30c4106e2073a8e`. No listing is distributed.

## Actual scalar ownership

Both thicknesses follow:

`ThinSpec display → f850 sole local moFeatureDimHandle_c → ff0 ParallelPlaneDistanceDim_c → f28 moLengthParameter_c → f58 live metres`

The first parameter is D5, the second is D6. Axial D1 comes from the ordinary end-condition display's separate owner chain. The feature, wall dimensions and axial depth must not alias. Parameter identity, override state and source spans remain part of the proof.

`getThickness` (`0x15acdc0`) selects `f08`; `getThickness2` (`0x15acdb0`) selects `f10`. Both use display virtual slot `0x868`, which resolves to `0x1746aa0` for `moDisplayDistanceDim_c`. That getter traverses dimension handles, including the path through `0x1702ae0`, rather than merely returning the saved `fad0` display cache.

The final corpus proves live D6 equals the independently collected reverse wall API value in all 40 files. Eight display caches differ. It does not prove whether changing D6 is active in modes 0, 1 or 2. Preserve the live parameter and the cached value separately.

The official [GetWallThickness contract](https://help.solidworks.com/2026/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IExtrudeFeatureData2~GetWallThickness.html) distinguishes the forward and reverse feature directions. It does not specify that an inactive control returns zero. The [thin-wall enum](https://help.solidworks.com/2026/english/api/swconst/SOLIDWORKS.Interop.swconst~SOLIDWORKS.Interop.swconst.swThinWallType_e.html) identifies modes 0, 1, 2 and 3. Mode 3 has no sample in this packet and remains unsupported.

## Open profile and dependent schemas

The complete source profile contains one line, two local endpoints and one external Origin proxy. It has exactly one local distance (`sgPntPntDist`), one axis relation and one coincidence. The axis is horizontal type 4 for 36 archives and vertical type 5 for the four basis-yz archives. The distance constrains the actual endpoint pair. The coincidence links the actual first endpoint to the owned Origin proxy, whose external component resolves through the current part to an actual Origin root.

`sgPntPntDist`, horizontal distance and vertical distance share serializer RVA `0x145d120` in this binary. The existing independent G2 grammar supplies the typed member order. `moSkDimHandleValG2_c` and `moSkDimHandleRadial_c` share `0x16f4da0`. `ThreeDRadiusDim_c` and `ParallelPlaneDistanceDim_c` share `0x16f1c60`. These exact class relationships close the original inherited graph; missing classes are not discarded.

`sgSketch` serializer is `0x144f790`. Named getters/setters identify sketch-use member `f134`, and the constrained-state setter identifies `f12c`. The observed state words are `f12c=2`, `f128=1`, `f130=2`, `f134=0`. The native API solver status uses a different domain. No equality between these raw words and the API enum is asserted. `f130` remains unclassified.

## Surface identity classes

`moThinOffsetSurfIdRep_c` has vtable `0x1e28590` and serializer `0xa69930`. It uses the common surface base `0xa67a20`, then signed integer `f38`, matching the structural grammar of the existing simple-surface representation.

`moThinClosingSurfIdRep_c` has vtable `0x1e2dae8` and serializer `0xa63480`. It uses the same base, then helper `0xa6aeb0` for signed integers `f38` and `f3c`, matching the existing end-face representation. The common base retains its actual embedded entity reference. These are typed source identities; no native face data is generated from a recorded payload.
