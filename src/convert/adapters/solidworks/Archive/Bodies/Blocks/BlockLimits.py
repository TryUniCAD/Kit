# the loader rejects any archived body that lacks this fixed class marker
KBlockMarker = bytes.fromhex("231dd571da8148a2a85898b21b89ef99")

# the loader refuses larger unpacked chunks so corrupt sizes cannot allocate memory
KUnpackedLimit = 0x100000

# the loader refuses larger packed chunks before it starts decompression
KPackedLimit = 0x200000

# many small chunks must not expand without a bound on the whole body
KTotalLimit = 1 << 28

# this length marks a skipped body whose meaning no saved part has shown
KSkipLength = 1

# a smaller body cannot hold its kernel byte length word marker and terminator
KMinimumLength = 29
