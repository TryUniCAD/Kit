# A closed prism can lose its area on the way to the body summary

A correctly reconstructed prism can have every face, the expected signed bounds, volume and centroid, yet still return `None` for `body.topology.surface_area`. The [previous reader](https://github.com/TryUniCAD/Kit/blob/036f4ae2438e74bc21fd81e6826fe84d6bee2400/src/convert/adapters/solidworks/Core/TypedResolved/Geometry/ColdPrism.py) discarded the analytic result after building the solid. The independent shell calculation restored volume and centroid alone.

Keep the analytic measures alongside the derived boundary until the SDK selects its active geometry. A saved partition can have a different depth from the editable feature. For example, the [cache control](../../../../../tests/Convert/Solidworks/Core/ConstrainedBossBrep/PresentCacheTests.py) pairs a 12 mm saved body with a 10 mm feature. Copying the feature's area to the saved body would report 2,800 mm² for a shell that measures 3,040 mm².

The [reader evidence](../../../../Changes/Solidworks/Inspection/Model/SolidworksPrismSurfaceArea.md#evidence) separates the eight regenerated files from saved-partition reads.
