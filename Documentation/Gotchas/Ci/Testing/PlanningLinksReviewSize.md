# A large planning source prevents generated-view review

The generated review budget fixture builds the planning views from tracked
inputs. Reviewer source reads accept at most 160,000 bytes per changed file.
The planning links file was 159,900 bytes before a new scope record. It grew
to 160,888 bytes after the record. The collector omitted the required links
source and could no longer verify the generated views.

Keep the bounded task in its owning record and live project if adding the
row would exceed the reviewable size. A larger planning register needs a
reviewable input layout before more claims are added to that file.

[Observed GitHub job](https://github.com/TryUniCAD/Kit/actions/runs/47453063678/job/145459509313)
