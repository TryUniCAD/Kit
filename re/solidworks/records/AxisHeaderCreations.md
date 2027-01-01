# Temporary axis reference creation logs

Offline corroboration against 58 pinned sketch sets found 12 temporary
axis surface references with producer IDs and times absent from their
producer spans in `Contents/Config-0-ResolvedFeatures`. A whole-stream
stamp search can select the wrong owner. The reference at 599515 for
feature 875 first occurs at 573721 in feature 876's span. The reference at
996587 for feature 732 also occurs at 988090 in feature 731's span.

The selected `Contents/Config-0-ModelHeader` uses the typed `moHeader_c`
prefix with two string-array objects and a counted `suObList`. Each
`moLogs_c` entry contains a counted `moStamp_c` list, followed by the
feature ID and name. The stamp body contains three little-endian u16
fields followed by a little-endian u32 time and a serialized action name.
The first word is 0 for Created, 1 for Modified, or 2 for Deleted. The
second word is 0 or 1 and the third is zero in these files. The layout
reuses the existing typed header grammar. The final feature link is
corroborated offline. Native selection and exact face identity have no
measurement in this replay.

| Asset stem | Producer | Surface reference offsets | Header stamp offset | Time offset | Header feature ID offset |
| --- | ---: | --- | ---: | ---: | ---: |
| CUIETA DE ENTRADA DE GASES | 875 | 599515 | 6442 | 6450 | 6472 |
| CULATA_DERECHO | 344 | 710398, 710943 | 4320 | 4328 | 4382 |
| CULATA_DERECHO | 496 | 750290, 752015 | 7728 | 7736 | 7758 |
| CULATA_DERECHO | 732 | 996587 | 9742 | 9750 | 9772 |
| CULATA_IZQUIERDO | 259 | 489536, 491057, 492304 | 4226 | 4234 | 4288 |
| CULATA_IZQUIERDO | 247 | 532164, 533381 | 3710 | 3718 | 3772 |
| CULATA_IZQUIERDO | 476 | 703079 | 7680 | 7688 | 7710 |

These are stream-relative offsets from the pinned reader. The three
resolved streams also have 1, 42, and 41 direct axis matches respectively
that witness the same class and file reference for a different feature.
The 84 offline guard mutations covered changes to class, file reference,
producer ID, name, or time, and duplicate or missing creation times.
