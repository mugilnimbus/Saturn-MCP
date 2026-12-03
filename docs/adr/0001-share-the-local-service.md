# ADR 0001: Share the local service

| Field | Value |
|---|---|
| Status | Implemented. This record describes the existing design. |
| Version | v0.1.0 |
| Requirements | US-002, US-003, US-007, NFR-001 |

## Context

| Force | Detail |
|---|---|
| Clients | Some clients launch a command over standard input and output. Others can use an HTTP endpoint. |
| Access | Both routes need the same workspace and harness checks. |
| Evidence | The dashboard and clients need one record of runs, stored output, and access changes. |

## Decision

Use one local HTTP service for tool execution, access checks, evidence, and administration. Keep stdio as a client transport that forwards to the service.

## Alternatives

| Option | Trade-off |
|---|---|
| HTTP only | One service and store. Clients that launch stdio commands need their own adapter. |
| Full service inside each stdio process | Each client can launch independently. Sharing policy, evidence, and the dashboard would need coordination between processes. |

## Consequences

| Effect | Detail |
|---|---|
| Benefit | Both transports use the same tools, authorization, and store. |
| Cost | Stdio needs a reachable service. It can start the local service on supported platforms. |
| Boundary | Harnesses can limit calls and folders. The shared store does not isolate one user's data from another's. |

See the [stdio request](../architecture/index.html#journey:stdio_request) and the [security boundaries](../SECURITY.md).
