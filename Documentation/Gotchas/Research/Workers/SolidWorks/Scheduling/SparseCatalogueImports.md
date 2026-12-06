# Sparse catalogue imports

Expected: materializing the CLI, SDK, research automation, SOLIDWORKS catalogue and stock control would suffice for a SOLIDWORKS-only catalogue command.

Actual: catalogue startup imports `InferenceGrid.CatalogueRuntime`, then `InferenceGrid.Provision`, `InferenceArchives` and `FusionCutExtentEvidence`. That module imports `decode_basics` and other committed helpers from `re/Fusion/Study`, including when the selected application is SOLIDWORKS. CF1 therefore failed before native capture with `ModuleNotFoundError: decode_basics`; its complete wrapper took 25.2132032 seconds, selected zero cases and opened no native instance. Its failed receipt remains preserved.

Materialize the committed shared dependencies or use a complete checkout. Before starting a licensed native measurement, independently import the catalogue, decoder and native runner modules and exercise the full public CLI path offline. Offline preflight must omit native-authoring/host options, and an unbounded programme must receive the existing durable stop request after preparation. CFP2 exercised that path and stopped through the public CLI with exit zero. This is import and shutdown evidence, not native qualification. Do not repair a partial checkout by changing SDK implementation or relabel its failed preparation as a successful trial.

See [the experimental policy](../../../../../Changes/Research/Supervisor/Catalogue/Scheduling/CatalogueLearnedCommitExperiment.md). Preserving the failed source view and using a fresh ready checkout/output retains the actual failure evidence.
