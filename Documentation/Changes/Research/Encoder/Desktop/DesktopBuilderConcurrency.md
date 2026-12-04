# Limiting native SOLIDWORKS builders

The desktop batch command accepts `--builder-workers N` to cap simultaneous author groups. It accepts values from 1 to 32. The effective limit is the lower of this value and `--workers`. By default, builders can use the full native worker ceiling. The limit applies to full-wave preparation, streamed preparation and fresh retry campaigns.

Builders still share the campaign’s CPU, physical memory and Windows commit checks with editors and verifiers. In streamed preparation a lower builder ceiling can leave capacity for an editor as soon as its files are ready. Depending on the mix of work, limiting builders can also lengthen preparation. `BatchResult.json` records the requested value and effective builder ceiling separately. `--files-per-builder` continues to determine native group size.

An installed CLI check rejected values 0 and 33. A builder limit of two with a global ceiling of one passed the builder range check and reached launch-offset validation. Each check used missing input paths and created no campaign output. Native throughput is measured with the [streamed preparation procedure](StreamedDesktopPreparation.md).

## Desktop trial

The builder-limited sample completed 24 of 24 trials in 584.8 seconds. The two streamed configurations also differ in editor and verifier group sizes. The measured difference applies to the combined settings. [Stage measurements](StreamedDesktopPreparation.md#matched-desktop-measurements)
