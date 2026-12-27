# Comparing Windows file timestamps across APIs

On Windows with Python 3.14 the synthetic readiness replay returned different creation times for the same SQLite backup through path and open descriptor checks. Comparing all timestamp fields across those interfaces incorrectly rejected the unchanged backup.

Compare identity, length and modification time between interfaces. Compare full timestamps before and after the copy within each interface. Require the independent digest and a quiescent source throughout replay.
