# A native capture receipt does not pin the SDK

## Expectation

A checkout with a full Git revision and a successful native compile might also
contain the complete SDK needed for offline decoding.

## Observed boundary

The campaign's PC snapshot at
`0153f4d4cf9bdbab4be3dd10ef8d44d6348d3f2f` contained its 27 pinned native
capture inputs. An attempted SDK inventory found missing tracked SDK files.
The capture receipt had never claimed to include those files.

## Workaround

Record capture and SDK revisions separately. Verify the SDK's own committed
source files and resources before decoding. The campaign used the existing
complete decoder checkout for historical results, then transferred only an
accepted SDK source snapshot for on-PC semantic checks. Raw CAD remained on the
PC. See the [native-window evidence](../../../../../Changes/Research/Capture/SolidworksReferenceNativeWindow.md).
