# A review can stop during image setup

The [review of PR 765](https://github.com/TryUniCAD/Kit/actions/runs/51672552377/job/159728869188)
admitted the request and prepared its input. The image build installed the pinned client, then
the catalog download returned HTTP 503. The model step was skipped. The
[unscored notice](https://github.com/TryUniCAD/Kit/pull/765#issuecomment-8047349347)
did not identify the failed step. This run gives no evidence about the account login.

The [last successful image publication](https://github.com/TryUniCAD/Kit/actions/runs/46335021770)
predated [source reader changes](https://github.com/TryUniCAD/Kit/commit/607e77db65b7f9adde347110bb500e5c7fa1f8ee).
The receipt checks every copied input. The publication workflow omitted the reader from its
push paths, so the existing image could no longer match and reviews needed a fresh build.

Keep the publication paths and receipt inputs aligned with the Dockerfile. Use the
[bundled catalog](../../../../Changes/Review/Runtime/OfflineReviewCatalog.md) during a build.
If setup fails, inspect the image step and the latest default-branch image publication.
After recovery, request reassessment with a fresh mention.
