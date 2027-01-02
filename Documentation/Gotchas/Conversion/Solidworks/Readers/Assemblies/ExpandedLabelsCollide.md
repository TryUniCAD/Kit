# Expanded occurrence labels can collide with real names

Kit formats a native placement as a component name, reference number and parent. A generated label such as `Gear-1@Case` can mean `Gear` with reference 1. Its first segment can also match a sibling named `Gear-1`. Splitting a name such as `Probe@Left` at the first separator can even identify another component.

The reader used the native mate string resolver on labels it had formatted itself. The resolver could reject an unambiguous placement or redirect its path, including every mate owned by a repeated subassembly.

Use the [expanded ID chains](../../../../../Changes/Solidworks/Inspection/Assemblies/SolidworksExpandedPaths.md) for identity and keep display text separate. The [two sibling contrasts](../../../../../../tests/Convert/Solidworks/Assembly/Expanded/OwnerPathTests.py) preserve the original stored mate strings. A genuine ambiguous string still requires separate resolution.
