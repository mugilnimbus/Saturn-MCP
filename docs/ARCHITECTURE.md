# Architecture

The [checked architecture model](architecture/index.html) owns Saturn's boundaries, components, flows, and data. Its three views show structure, journeys, and stored records.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/architecture-dark.svg">
  <img src="images/architecture.svg" alt="Saturn system boundary and external systems">
</picture>

| Process or store | Responsibility | Owns |
|---|---|---|
| Saturn HTTP service | Serve tools, apply policy, run commands, and manage research | Shared access and evidence stores, model lifecycle |
| Client-launched commands | Forward tool calls over standard input and output (stdio). Relay shell hooks | One client connection |
| Command line | Set up clients, manage local configuration, and inspect evidence | The current command's operation |
| Dashboard | Show service data and offer local controls | Browser appearance preferences |
| Saturn home | Keep settings, policy, credentials, install records, backups, and data | Local state outside the checkout |
| Client configuration | Store each client's Saturn registration and optional hooks | Client-owned files. Saturn writes its entries after confirmation |
| Local model server | Answer constrained model requests | Model execution and loaded instances |

See [API contracts](API.md) for wire and configuration formats. See [security](SECURITY.md) for trust boundaries and limits.

| Decision record | Scope |
|---|---|
| [Share the local service](adr/0001-share-the-local-service.md) | Transport, execution, and stored evidence |
| [Enforce access in the local service](adr/0002-enforce-access-in-the-local-service.md) | Local ownership and permissions |
| [Keep the model optional](adr/0003-keep-the-model-optional.md) | Model-free operation and evidence review |
| [Use one versioned benchmark corpus](adr/0004-use-one-versioned-benchmark-corpus.md) | Reproducible evaluation and review |

## Service layers

| Layer | Responsibility | Allowed dependencies |
|---|---|---|
| Domain | Policy, command grammar, text operations, digests, and record types | Standard library |
| Application | Use cases, workspace selection, access, recording, and dependency interfaces | Domain, Pydantic, LangGraph |
| Infrastructure | Files, processes, SQLite, configuration, client writers, and model servers | Domain and application interfaces |
| Transport | Model Context Protocol (MCP), dashboard API, hooks, and stdio | Application and composition container |
| Bootstrap | Startup settings, composition, command line, and process control | Inner layers |

The layer test checks dependency direction. The hook relay imports only the standard library.

## Runtime and data

| Event | Behavior |
|---|---|
| Local stdio connection | Use the running service. If it is stopped and startup is available, start it after finding a harness credential |
| Managed startup | Use PowerShell on Windows or one transient user systemd service per port on Linux |
| Explicit service address | When `SATURN_URL` is set, connect to that address without starting a service |
| Service startup | Mark orphaned runs as interrupted and record the start |
| Shutdown | Drain HTTP for the grace period, cancel unfinished requests, and unload models Saturn owns |
| Command cancellation | Stop the owned subprocess tree |
| Settings or policy change | Apply valid revisions on the next checked request and record the change. Keep the last good revision when validation fails |
| Command-line administration | Open the same store without running service startup bookkeeping |

Saturn uses one locked SQLite connection with write-ahead logging. The schema starts at version 100. Saturn refuses an older, incompatible store.

| Data | Owner | Lifetime |
|---|---|---|
| Runs, spans, and model-call previews | Telemetry store | No automatic expiry |
| Full request, response, and model bodies | Telemetry store | 48 hours |
| Artifacts | Artifact store | 48 hours by default, subject to a size budget |
| Harnesses, token hashes, and audit events | Access store | No automatic expiry |
| Settings and policy | Settings and policy files | Until changed |
| Plain client tokens | Credential files | Until rotation or revocation |
| Client install records and backups | Installation store | Install record until disconnect. Backups remain |
| Appearance | Browser | Per browser |

## Journeys

| Journey | Checked view |
|---|---|
| Install the checkout and preserve existing settings | [Guided setup](architecture/index.html#journey:checkout_guided), [existing environment](architecture/index.html#journey:checkout_existing) |
| Use a local connection | [Stdio request](architecture/index.html#journey:stdio_request), [automatic startup](architecture/index.html#journey:stdio_windows_start) |
| Preview a client change and recover from failure | [Client preview](architecture/index.html#journey:connect_claude_preview), [file write failure](architecture/index.html#journey:connect_write_failure), [record failure](architecture/index.html#journey:connect_record_failure) |
| Run a command and enforce its workspace | [Inline command result](architecture/index.html#journey:command_inline), [workspace authorization](architecture/index.html#in:saturn.service.ingress.workspace), [cancellation](architecture/index.html#journey:command_cancel) |
| Read stored output and review its evidence | [Read by line](architecture/index.html#journey:query_lines), [answer with citations](architecture/index.html#journey:ask_answer), [failed review](architecture/index.html#journey:ask_review_failure) |
| Change access and inspect evidence | [Rotate access](architecture/index.html#journey:access_rotate), [dashboard runs](architecture/index.html#journey:dashboard_runs), [stored run record](architecture/index.html#data:run) |

The [dashboard guide](../apps/web/README.md) owns screen tasks and frontend conventions.

## Verification strategy

Use an isolated Saturn home for automated checks. Run `uv run --no-project python scripts/check.py` from the repository root. See the [development commands](../README.md#development) for targeted checks.

| Risk | Verification |
|---|---|
| Incorrect permission or workspace decision | Exercise missing, duplicate, revoked, and expired credentials. Check tool permissions, path containment, and command deny rules |
| Partial client installation | Cause a later write or install record to fail. Check that files are restored and existing access is preserved |
| Startup or shutdown breaks the service | Exercise checkout setup, isolated dashboard startup, stdio forwarding, concurrent Linux startup, and subprocess cancellation |
| Bad or unavailable model response | Exercise missing models, invalid structured output, and failed citation review. Keep real-provider compatibility checks separate |
| Dashboard regressions | Run automated type, state, and build checks. Use separate browser checks for keyboard behavior, polling, and dialogs |
| Misleading performance or quality results | Validate the corpus and compare compatible runs under the [benchmark contract](../bench/README.md) |
| Drift between diagram and implementation | Run `node docs/architecture/check.mjs` after model changes. Check contract behavior in integration tests |

Run hosted checks for Linux and Windows before release. Local Windows type analysis does not execute the Windows launcher.
