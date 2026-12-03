# ADR 0002: Enforce access in the local service

| Field | Value |
|---|---|
| Status | Implemented. This record describes the existing design. |
| Version | v0.1.0 |
| Requirements | [US-003, US-011, NFR-001](../REQUIREMENTS.md) |

## Context

| Force | Detail |
|---|---|
| Client approval | A client can ask the developer before a tool call. Its approval mode is not part of Saturn's request. |
| Command execution | Saturn runs approved commands under the developer's operating-system account. |
| Administration | The local developer manages client connections, policy, and stored evidence. |

## Decision

Bind Saturn to loopback. Require an active bearer credential for MCP calls. Enforce tool permissions, workspace limits, and command policy in the service before execution.

## Alternatives

| Option | Trade-off |
|---|---|
| Rely on each client's approval mode | Less policy in Saturn. Direct requests and clients with different modes would have different enforcement. |
| Add separate accounts and isolated storage | Supports a different trust model. Requires per-user storage, a remote administration design, and rules for commands run on behalf of each user. |

## Consequences

| Effect | Detail |
|---|---|
| Consistency | HTTP and stdio requests pass through the same access checks. |
| Ownership | The developer can narrow or revoke each harness independently. |
| Boundary | Saturn policy applies to calls through Saturn. It does not sandbox commands or isolate stored evidence by user. |

See the [workspace check](../architecture/index.html#journey:workspace_harness), [command refusal](../architecture/index.html#journey:command_refused_deny), and [security contract](../SECURITY.md).
