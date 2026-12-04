# Attribute creation truncates a value at NUL

Fusion build `2706.1.17` accepted a component attribute creation request containing the string `before\u0000after`. Immediate public API readback returned only `before`. The capture harness detected the mismatch before saving, recorded the case as failed and produced no archive for it. Healthy controls before and after the batch passed.

Compare attribute readback with the exact requested group, name and value before saving and again after reopening. Do not equate agreement between two already-truncated readbacks with preservation of the requested value. An oracle input containing NUL must fail this exact-preservation check; stripping or replacing the character is not a successful capture. This observation does not establish that the native file grammar cannot represent NUL, and it does not authorize changing strings while decoding existing files.

The independent primary case in the same batch used one component, two attribute groups and three attributes. It retained every exact requested string before and after save/reopen, with the expected one-body geometry.

Evidence: job `104170fac9c4722f44fd0cec356bb6d3`, report SHA-256 `8b3e277cbdf48898aac270009428bb596eb2bf0c6be069a3e0cc8e40708264f6`; successful primary archive SHA-256 `234b4026d68b33bcefa6213ffadb4e31472cb92e1528e50f9434bf5d0627374c`.
