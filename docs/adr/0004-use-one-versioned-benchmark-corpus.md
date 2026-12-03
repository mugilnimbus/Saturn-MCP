# ADR 0004: Use one versioned benchmark corpus

| Field | Value |
|---|---|
| Status | Implemented. The current corpus remains provisional until independent review. |
| Version | Corpus 0.2.0 |
| Requirements | [US-009, AC-009.1, NFR-007](../REQUIREMENTS.md) |

## Context

| Force | Detail |
|---|---|
| Comparability | Different workers and workloads need the same inputs and expectations for a fair comparison. |
| Coverage | Quality, latency, load, cancellation, and regression checks use different schedules. |
| Bias | Closely related examples across development and evaluation can make results look stronger. |

## Decision

Use one versioned manifest of cases, assets, and expected results. Select cases from it for every benchmark workload. Split by source family and require independent semantic review before freezing the corpus.

## Alternatives

| Option | Trade-off |
|---|---|
| Make a separate dataset for each workload | Easier to tune each test. Differences can come from the inputs instead of the worker or workload. |
| Use a shared corpus with no holdout | More examples for tuning. Results give less evidence about cases the project did not tune against. |

## Consequences

| Effect | Detail |
|---|---|
| Reproduction | Record the corpus digest, schedules, model settings, and execution environment. |
| Change control | A change after freezing creates a new corpus version. Verify compatibility before comparing results with an earlier version. |
| Limit | A versioned corpus does not remove all bias. Results remain provisional while independent review is pending. |

See the [benchmark contract](../../bench/README.md#one-corpus) and the [pending-review path](../architecture/index.html#journey:golden_corpus_pending_review).
