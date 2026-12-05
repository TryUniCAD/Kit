# Research test basenames must be unique

Expectation: separate recipe subdirectories allow CompilerTests.py or SelectorTests.py
fixtures to be collected together with existing recipe fixtures.

Actual behavior: these directories are not Python packages. The existing pytest
import mode registers modules by basename, so duplicate names fail collection with
an import-file mismatch before any process proof runs. The combined simple-hole,
chamfer and fillet collection exposed both collisions.

Workaround: use distinctive basenames for new modules, such as HoleCompilerTests.py
and HoleSelectorTests.py, and prove them in the same process suite as the existing
fixtures. Do not mask the failure with a special local import mode or discard an
existing recipe test. The initial collection failure is retained in the task's
acceptance evidence.
