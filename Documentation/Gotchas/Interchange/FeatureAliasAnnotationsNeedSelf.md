# Feature alias annotations need Self

Separating legacy enum attributes into a typed mixin can introduce a runtime reflection failure if its annotations refer to `FeatureKind` through a `TYPE_CHECKING`-only import. `get_type_hints(FeatureKind)` then raises `NameError: name 'FeatureKind' is not defined`, even though ordinary attribute access succeeds.

`FeatAliases` uses `ClassVar[Self]` instead. It retains the concrete enum subtype in Mypy and Pyright while runtime annotation inspection resolves without a circular import. Compatibility attributes bind only after canonical enum construction, so they remain identical enum members without entering the existing pruned member map.

The [enum repair evidence](../../../re/CadCampaign20261204/FusionMoveSemantics/EnumRepair/ProcessChecks.json) covers all 23 members, every alias, runtime type hints, pickle/JSON wire identity and complete native document serialization.
