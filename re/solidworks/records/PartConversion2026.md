# Part conversion record, SOLIDWORKS 2026

Checker: [CheckPartConversion.py](../../tooling/sw2026/CheckPartConversion.py). Python 3.13.0, stock zlib 1.3.1. SOLIDWORKS was not started.

| Finding | Status |
| --- | --- |
| A cold read plus the shared constructors gives the source file again for 28 parts in seven families | CONFIRMED offline by byte equality, 11 files with retained native receipts |
| The 18 native-only history rows of a generated part are derived from the editable model | CONFIRMED for these families, because the file is rebuilt without them |
| `pd_f78.ff0.f00` holds the support plane of each sketch, also for the Right Plane | CONFIRMED. The reader called this support `stream-order` before |
| A stored metre word maps to one decimal length of at most 15 digits | CONFIRMED by the edit checks. The displayed value `word / 0.001` is not always that length |
| An ellipse stores its centre and axis end points, not its radii or its direction | CONFIRMED. A unit axis and two radii that give the same words are sufficient |
| Section and path edits of one sweep give the independently measured second sweep | CONFIRMED by receipt `SdkStandardSweepReceipt01.json`, file `e5c7565141dac97b7a7c331a9c7317a3a1bfdfc217915319ec91af18e4f8b9da` |
| `moAtom_c.f140` of each stock, its producer `f130`, and `moCompSolidBody_c.f108` with `refs` in the cut identify the two bodies and the cut target | CONFIRMED for generated files. Both boxes equal the native receipt before and after its depth edit. OPEN for files that SOLIDWORKS saved |
| `MergeResult = 1` on the second stock means that the part has one body | REFUTED. The native receipt has two bodies because the stocks do not touch |
| Other edited sizes and the 17 pending parts open and rebuild in SOLIDWORKS | OPEN. They need a native batch |

## Exact lengths

Each family keeps the conversion rule of its constructor. Circle, line loop, sized rectangle, cut and shell use `length * 0.001`. Ellipse, chamfer and sweep use `length / 1000`.
The readback tries short decimal lengths first and then the nearest floats. It accepts a length only when the constructor rule gives the stored word.
The cut sketches have no typed points, so the stored words come from the sketch record.

## Known limits

- The readback check compared a shorter reader route before. It missed `MergeResult`, `TwistAngle` and the density. It now uses the public reader.
- The reader shows a shell wall two times: as `word / 0.001` in the feature and as `word * 1000` in the parameter. For a wall of 7.375 mm these floats differ. The readback uses the stored word only.
- No open shell part has a native receipt.
