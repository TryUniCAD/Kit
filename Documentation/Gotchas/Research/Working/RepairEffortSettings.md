# Worker settings can change after the supervisor reads them

A supervisor pin alone cannot bind a later file read in the repair worker.
Pass that same digest to the worker and parse only the verified bytes before
selecting a level or reserving provider calls.
