# A prechecked backup destination may be occupied at rename

A destination check before copying cannot reserve the final directory. On POSIX a directory rename can replace another empty directory, while the Windows operation refuses an occupied target.

Require an exclusive rename operation at publication. If the platform cannot supply it, stop with the staged backup unpublished. The Windows process exercise preserved the competing empty destination and removed only the private staging tree.
