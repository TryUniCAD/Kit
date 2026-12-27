# Reader replay worker import order

A Windows process pool starts new Python interpreters. Each worker inherits
the parent's Python search path. The qualification owner's automation directory
can precede the dispatcher directory on that path.

The first offline pool replay imported the owner's older `RepairReader.py`.
It stopped because that version had no `ReplayImports` function.

Put the dispatcher script directory first in each worker initializer before
loading the replay module. Then load the reader SDK and qualification modules
from their pinned checkouts.

See the [reader baseline cache verification](../../../../../Changes/Research/Supervisor/Catalogue/Scheduling/RegistryDelivery/ReaderBaselineCache.md).
