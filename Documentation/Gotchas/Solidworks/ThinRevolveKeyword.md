# Thin revolves use different names in saved and reopened data

A feature reported as `RevolutionThin` by the native API has the binary
class `moRevolutionThin_c`. Its saved keyword says `Revolve-Thin`.
Case folding alone cannot match the API spelling. Map both spellings
explicitly and preserve the original source attributes. Do not treat
a thin wall as a solid sweep.

See the [reader evidence](../../Changes/Research/Readers/SolidWorks/FeatureOwnership/ThinRevolveKeyword.md).
