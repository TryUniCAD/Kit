# A large prompt can still omit most code

The [review of PR 765](https://github.com/TryUniCAD/Kit/actions/runs/51675866974)
at `366c63b533c78a32cc6b18b189bb20f844e8f22e` took 8.264 seconds in the model.
Its 576,326-byte prompt selected 18 of 68 changed files. Two excerpts were truncated.
The 36,000-byte diff limit excluded the opening workflow and every changed test.
The prompt also contained two copies of unchanged text from a planning register.

Check the selected paths, truncation flags and actual reasoning level before drawing
conclusions from model duration or total input tokens. Queue time measures a separate delay.

Replaying the archived input and manifest through the [revised collector](../../../Changes/Review/Runtime/AdaptiveReviewDepth.md)
and prompt builder selected 55 files, including all 39 complete diffs under `.github`, `tests` and `tools`.
Two documents were truncated. Both versions of the supplied planning register reconstructed byte for byte.
The prompt occupied 490,192 bytes. This replay made no model request and establishes no billing or verdict change.
