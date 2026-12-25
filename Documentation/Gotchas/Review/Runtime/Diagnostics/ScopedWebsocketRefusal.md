# Scoped review WebSocket refusal

A Responses provider can reject a WebSocket upgrade even though streaming HTTP reaches the same endpoint. With the pinned reviewer CLI and synthetic local account, a rejected upgrade produced a zero-token failed turn with empty error messages; the prior hosted failure retained too little detail to establish the same cause. Scoped review now selects HTTP directly and keeps its existing zero-retry and nonapproval behavior. This does not repair HTTP, authentication or account discovery failures.
