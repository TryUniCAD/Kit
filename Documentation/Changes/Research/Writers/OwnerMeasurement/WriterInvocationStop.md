# Check writer stop state after charging

Pass the admission callable directly to the [parent bridge](WriterParentBridge.md). The bridge invokes its `recheck_stop` hook after validating the exact dispatch and before calling the observer. The stop callback must return exactly `False`. A stop, unknown state or exception leaves the durable charge unreturned. Preserve it for owner reconciliation. The observer has not been called if this check failed.

Custom contexts without the hook keep the earlier behavior. Wrapping the callable can hide its hook. Keep the owner lock and the native launch controls in place because a stop may still arrive after this check.

Five synthetic subprocess cases covered dispatch, stop, unknown stop, exception and a legacy context. Each post-charge refusal retained one unreturned charge and made zero observer calls. The existing six-role accounting, contention and interrupted-charge smoke also passed. No native dispatch was attempted.
