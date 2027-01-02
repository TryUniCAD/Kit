# Ellipse point slots widen after an escape value

`sgEllipse` stores its point slots as 16-bit words. When a word is `0xffff`, a 32-bit slot follows it. A reader that treats `0xffff` as "no point" loses its place by four bytes.

The flag word of ellipses and slots may hold only the values 0, 1, 4 and 5, because the loader tests bits 0 and 2 and nothing else. The reader refuses the rest.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedFeatureTools.md) for the evidence and limits.
