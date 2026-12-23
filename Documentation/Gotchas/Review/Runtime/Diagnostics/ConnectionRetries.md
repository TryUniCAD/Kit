# A failed connection can bypass both retry limits

Setting `request_max_retries` and `stream_max_retries` to zero was expected to stop the client after one connection failure.
With CLI 0.171.0 and the arguments from `5db90d953bfbbd2029d0877310476d727407d40b`, a local server with an untrusted certificate observed three TLS handshakes in 22 seconds.
It received no HTTP request.
The host issued a timeout report after one client launch.

The [client enables connection recovery by default](https://github.com/openai/codex/blob/ccf9be8cc458bd6b8336fe84d68d8893f2691a5e/codex-rs/features/src/lib.rs#L1639-L1644).
Its [connection failure path](https://github.com/openai/codex/blob/ccf9be8cc458bd6b8336fe84d68d8893f2691a5e/codex-rs/core/src/responses_retry.rs#L104-L132) runs before the stream retry check.
Pass `--disable unbounded_connection_retries` as well as both zero limits for a single scoped attempt.

The [client check](../../../../../tests/Policy/ReviewBundle/ScopedClient.cjs) counts connections to a loopback server that cannot complete a TLS handshake.
With the flag, the client opened one connection, sent no HTTP request and reported a failed turn.
Count connections as well as requests and client launches.
The [hosted failure](https://github.com/TryUniCAD/Kit/actions/runs/51459172199) has no recorded transport cause.
