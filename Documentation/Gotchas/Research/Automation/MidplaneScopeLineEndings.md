# Generated scope can change line endings

A Windows working template can use CRLF while the generated reader patch stores LF. A byte comparison then rejects the exact scope just emitted. Compare the scope with CRLF normalized to LF, preserve both hashes in the receipt and still require the original input bytes to remain unchanged during generation. A different field or any other content change remains a conflict.

The [typed scope exercise](../../../Changes/Research/Working/Offline/TypedMidplaneSelectors.md) covers both cases.
