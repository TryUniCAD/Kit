# P02 scene and exploded-view map

The environment alias is a compact `moEnvFolder_c` object reference in
`Contents/Config-0-ResolvedFeatures`. It occurs after Solid Bodies and before
`moInkMarkupFolder_c`. Resolve its allocation to the configuration archive
rather than trusting a fixed object index. The layer below the alias defines
one ambient and three directional rows in the order saved by the configuration.

Known evidence. The node names follow each typed scene class token with a
`moNodeName_c` pointer and serialized text. The configuration parser verifies
the children and the complete archive extent. The P02 reopen tree verifies
the identities and order. The light payload remains native-only.

The unnamed id 19 keyword is retained. The standalone configuration parser
independently requires the typed `moPrtExplViewManager_c` optional children
and word-to-object map to be empty. The resolved stream provides no feature
record for id 19. The independent timeline omits that row.

Refuted. Keyword ordering does not describe the native feature timeline.
The presence of the exploded-view keyword alone does not establish a native
feature, even though its manager has saved configuration bytes.
