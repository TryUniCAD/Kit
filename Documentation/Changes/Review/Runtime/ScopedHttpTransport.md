# Scoped review HTTP transport

Adaptive account review uses streaming HTTP for the existing Responses endpoint when it makes its single scoped assessment. It retains the configured model, OpenAI authentication, output schema, isolation, low reasoning, spending limit and zero request and stream retries. It does not infer a verdict after a transport failure.

A pinned 0.171.0 CLI process with synthetic ChatGPT authentication and local discovery completed a nonapproving structured report over exactly one HTTP request while the fixture refused WebSocket upgrades. A local HTTP 400 produced one request and a failed turn with no report. The existing scoped runtime process checks retain failure and secret exclusion. The container compatibility suite also exercises the pinned binary with this local fixture; its hosted run remains required.

The earlier hosted failure discarded its error detail, so this change does not establish its cause or prove hosted acceptance. Protected deployment remains separate.
