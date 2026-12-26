# An equation moves the sketch to another stream

A sketch record is usually in `Contents/Config-0-ResolvedFeatures`.
When an equation uses a size of the sketch, the equation is written first, in `Contents/Config-0`. The full sketch is then written there. The features stream holds only a reference to it.

A scan of the features stream finds no lines in such a sketch. Use the linked typed graph, which shares one object map between both streams.
