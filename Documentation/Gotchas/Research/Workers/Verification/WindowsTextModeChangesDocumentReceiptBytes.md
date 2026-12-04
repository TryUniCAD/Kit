# Windows text mode changes document receipt bytes

A JSON receipt must hash the bytes actually written. Python text output on Windows can translate line feeds to carriage-return and line-feed pairs. Hashing `document.to_json().encode("utf-8")` and then writing the string with default text mode can therefore produce a different file hash.

The offset-plane complete-document comparator originally used that inconsistent pair. Review found it before the comparator ran. The corrected checker writes explicit UTF-8 bytes through exclusive binary mode and compares the written bytes with the same encoded-byte hash. The original text-mode checker is preserved as `CompareCompleteDocsTextMode.py` under `re/CadCampaign20261204/SolidWorksOffsetPlaneSemantics/BoundIntent/`. No failed native measurement is attributed to that correction.

Full document JSON remains private on the CAD PC. Published receipts contain only approved hashes, counts and semantic comparisons. Keep raw private report hashes separate from canonical LF JSON copies intended for Git.
