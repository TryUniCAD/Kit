# Ten-file timing check

All ten pinned inputs decoded strictly on SDK `8c1b6e8c5aee5a0190730d8507cdb34f1739e17b`.

| CLI work | Seconds |
| --- | ---: |
| Setup | 0.023 |
| Five SOLIDWORKS parts | 11.669 |
| Five Fusion controls | 21.885 |
| Overall concurrent CLI run | 21.911 |

The CLI timer includes source checks, SDK reading, model validation, typed JSON reconstruction, receipt generation and durable publication. Installation, project claim and later audits are excluded.

## Separate instrumented replay

| Stage | SOLIDWORKS seconds | Fusion seconds |
| --- | ---: | ---: |
| SDK source hashing | 0.579 | 0.559 |
| SDK preparation/import | 0.735 | included in first read |
| Parse, validate and reconstruct | 0.888 | split below |
| Read document | included above | 1.830 |
| Encode and typed reconstruction | included above | 2.723 |
| Build receipt | included in asset processing | 1.173 |
| Instrumented overall process | 2.540 | 6.668 |

This was another real decode in separate processes with temporary wrappers around unchanged functions. Its cache and load conditions differ from the CLI run. Inclusive asset/decode timings in the JSON overlap their child stages and must not be added. The timing difference does not isolate launcher overhead or establish a controlled performance regression.
