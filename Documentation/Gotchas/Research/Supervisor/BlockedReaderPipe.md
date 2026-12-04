# A request can block before the response deadline

The expected response timeout does not bound a synchronous stdin write. When a live reader stops consuming input, a permitted request larger than the pipe buffer can block before response reading starts. Closing stdin first can also wait on the active writer stream lock.

The resident reader client runs write and flush in its owned executor with a deadline. On failure it terminates the owned process before stream closure, releasing the blocked pipe operation and allowing executor shutdown. Windows termination covers the existing job and interpreter descendants.

`re/automation/ReaderSessionFixtures/StalledClientScenario.py` exercises a real nonreading child with a 2 MiB request. The local Windows run reached its 0.5 second deadline and completed owned-process cleanup in 0.525 seconds. `tests/CliResearch/ReaderSession/ClientTests.py::CheckWriteDelay` registers this process check in the existing complete suite.
