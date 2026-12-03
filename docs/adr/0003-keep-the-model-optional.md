# ADR 0003: Keep the model optional

| Field | Value |
|---|---|
| Status | Implemented. This record describes the existing design. |
| Version | v0.1.0 |
| Requirements | [AC-001.2, AC-006.1, AC-006.2](../REQUIREMENTS.md) |

## Context

| Force | Detail |
|---|---|
| Availability | Developers can use Saturn without a worker or when the model server is unavailable. |
| Evidence | Long output can be reduced with code. Research and model-generated facts need source support. |
| Portability | Connection compatibility and answer quality can differ across providers and workers. |

## Decision

Keep deterministic digests and evidence retrieval available without a model. Use a configured worker for research and optional enrichment. Keep a model claim only after a separate review accepts it against its cited text.

## Alternatives

| Option | Trade-off |
|---|---|
| Require a model for each digest | One summarization path. Model outages and setup failures would block ordinary digests. |
| Use only deterministic extraction | Predictable output without model calls. Cannot provide the same question-based synthesis. |
| Return any claim with a valid line reference | Lower latency than a second review. An existing line can still fail to support the claim. |

## Consequences

| Effect | Detail |
|---|---|
| Fallback | Preserve deterministic findings when model enrichment fails. Omit unsupported claims. |
| Cost | Claim review adds a model call and can reject a supported claim. |
| Evidence | Accepted claims retain their source references. Review can still make mistakes. |

See [model-free digests](../architecture/index.html#journey:digest_no_model) and [failed claim review](../architecture/index.html#journey:ask_review_failure).
