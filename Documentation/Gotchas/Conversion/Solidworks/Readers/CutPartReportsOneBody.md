# A cut part with two bodies reads back with one body

## Expectation

A part has two separate stocks. A through cut changes only the first one. The reader reports two bodies and the body that the cut selects.

## Actual behavior

The reader reports one body, `sldprt:body:1`, with the cut as its final feature. It reports the second stock as `join`, because the file asks for a merge. The two stocks do not touch, so SOLIDWORKS keeps two bodies. The reader does not return a body selection.

The selected stock is not lost. It is in `input_feature_ids` of the cut. The untouched stock is not in that list.

## Workaround

[ReadColdCut](../../../../../src/convert/adapters/solidworks/Core/Preparation/Readback/ReadColdCut.py) gets both bodies and the selection from the feature inputs. It is correct only because the complete file is then written again and compared.
Do not use the body count of the public read for such a part. The measured JSON has both bodies.

The two bodies are proven by the native measurement in [TwoStockColdNative01.json](../../../../../re/solidworks/measurements/2026/TwoStockColdNative01.json).
