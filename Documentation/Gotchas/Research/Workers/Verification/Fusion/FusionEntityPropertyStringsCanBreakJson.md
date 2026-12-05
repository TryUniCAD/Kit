# Entity property text can contain invalid JSON strings

The internal `PEntity.Properties` command returned a literal newline within the Unicode API attribute value in discovery case `02-unicode`. `json.loads` rejected it as an invalid control character. Public API readback before save and after reopen retained the exact Unicode and newline value.

Capture the original command text before attempting JSON parsing, and retain both that text and the parsing diagnostic on failure. Do not normalize the attribute value or accept a modified value as equivalent. The first discovery batch retained the parse error and native archive but omitted the raw failed command result; later capture revisions preserve it.

Evidence: job `dd2d973d184b19fcbadab10f06f5ddca`, report SHA-256 `afbc8cfcea5edfb20467c965f9c4206b85972208ad9e551c3c43ec6730670488`.
