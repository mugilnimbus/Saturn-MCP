# Requirements

Saturn MCP · v0.1.0

This document records the current release scope and acceptance criteria. Open decisions do not change the product contract.

## Users

| User | Needs to do | Needs to see |
|---|---|---|
| Developer | Set up Saturn, choose what each client can do, and investigate results | Connection health, permission decisions, stored evidence, and changes |
| MCP client | Run allowed work and retrieve relevant evidence | Short results, references to full output, and clear refusals |

## User stories

| ID | Story | Priority | Release |
|---|---|---|---|
| US-001 | As a developer, I want to set up and check Saturn locally so that I can use it in my projects. | Must | v0.1.0 |
| US-002 | As a developer, I want to connect or remove a client without replacing unrelated settings so that I can keep my existing setup. | Must | v0.1.0 |
| US-003 | As a developer, I want to limit access by client, tool, command, and folder so that a request stays within my policy. | Must | v0.1.0 |
| US-004 | As a client, I want short command results and digests of long results so that I can use the relevant output. | Must | v0.1.0 |
| US-005 | As a client, I want to read, search, or retrieve only the evidence I need so that I can continue with less context. | Must | v0.1.0 |
| US-006 | As a client, I want model-assisted answers with checked source references so that I can inspect the evidence. | Must | v0.1.0 with a configured worker |
| US-007 | As a developer, I want to inspect calls and access changes so that I can see what ran and why. | Must | v0.1.0 |
| US-008 | As a developer, I want optional shell hooks so that noisy commands can use Saturn from supported clients. | Should | v0.1.0 |
| US-009 | As a developer, I want repeatable tests with one shared corpus so that I can compare results across workloads. | Should | Provisional benchmark |
| US-010 | As a developer, I want automatic startup on Linux so that a connected client can use Saturn after the service stops. | Should | Unreleased |
| US-011 | As a developer, I want separate user accounts or remote administration. | Won't | Outside the local service scope |

## Acceptance criteria

| ID | Story | Given | When | Then |
|---|---|---|---|---|
| AC-001.1 | US-001 | A fresh checkout with supported tools | Run setup twice | The dashboard builds, isolated health passes, and the second run preserves the Saturn-home configuration. |
| AC-001.2 | US-001 | No worker model is configured | Run an allowed command with long output | Saturn returns a deterministic digest and an artifact reference. |
| AC-002.1 | US-002 | A supported client with existing settings | Confirm a connection preview | Saturn updates its entries and keeps unrelated settings. |
| AC-002.2 | US-002 | An installation writes some files before a file or installation-record error | The installation fails | Saturn attempts to restore completed writes and revoke only access created for the installation. It reports incomplete recovery. |
| AC-003.1 | US-003 | A request has invalid access, a denied path, or a denied command | Call the tool | Saturn refuses the request before the requested action takes place. |
| AC-004.1 | US-004 | An allowed command returns output | Call Run | Short output returns inline. Long output returns a digest and a reference to retained evidence. |
| AC-005.1 | US-005 | An allowed workspace contains a text file | Call Read or Search | Saturn returns numbered lines or matches within the response budget. |
| AC-005.2 | US-005 | A valid artifact reference | Query by line range or pattern | Saturn returns the requested evidence. It refuses expired references and invalid selectors. |
| AC-006.1 | US-006 | A worker proposes claims and source lines | Saturn checks the claims | Saturn returns model claims only when the review accepts the original claim with valid citation indexes. |
| AC-006.2 | US-006 | A claim review fails or rejects a claim | Saturn prepares its response | Saturn omits the claim and keeps any deterministic findings. |
| AC-007.1 | US-007 | A tool call or access change is recorded | Inspect its run or event | Saturn shows the result or decision and the available caller, workspace, or actor details. |
| AC-008.1 | US-008 | A supported hook has permission to handle a command | Run a command outside its scope or with the bypass set | The relay keeps the original shell behavior. |
| AC-009.1 | US-009 | A corpus with pending independent review | Validate the corpus | Validation reports integrity and freeze readiness separately. Results remain provisional. |
| AC-010.1 | US-010 | A stopped local service, user systemd, and two configured clients | Both clients connect through stdio | One shared service starts. Both clients can list tools and make permitted calls. |
| AC-010.2 | US-010 | An explicit `SATURN_URL` | Connect through stdio | The bridge uses that endpoint without starting a local service. |

See the [checked architecture model](architecture/index.html) for the corresponding request and recovery paths.

## Quality targets and limits

| ID | Category | Requirement or limit | Verification |
|---|---|---|---|
| NFR-001 | Local access | Bind the service to loopback. Require an active bearer credential for MCP calls. | Host, token, and harness checks |
| NFR-002 | File input | Refuse file reads above 5 MB. Respect workspace boundaries and refuse protected credential files. | File and policy contract tests |
| NFR-003 | Hook input | Refuse hook request bodies above 8 MB. Continue normal shell behavior when the relay fails. | Hook size and fallback tests |
| NFR-004 | Retention | Keep full trace payloads for 48 hours. Keep run records and previews until the data store is replaced. | Store expiry tests and [data lifetime](ARCHITECTURE.md#runtime-and-data) |
| NFR-005 | Recovery | Preview client installation and recover from application write or recording errors. Report incomplete recovery. | Installation rollback tests |
| NFR-006 | Compatibility | Check guided setup and the project suite on Linux and Windows. | Local checks and the manual CI matrix |
| NFR-007 | Performance | Report complete-workflow latency and throughput under recorded conditions. | [Benchmark contract](../bench/README.md). Historical results define no production latency target. |
| NFR-008 | Data recovery | Document how to back up and restore the local Saturn home. | [Backup and restore](../README.md#backup-and-restore). Recovery objectives require an owner decision. |

## Baseline status

| ID | Requirement | Current evidence or gap |
|---|---|---|
| BASE-01 | Error codes and messages | Tool failures have stable codes. See [MCP tools](API.md#mcp-tools-owner-saturn-service). |
| BASE-02 | Startup configuration validation | Startup validates process settings. Invalid live settings keep the last valid values. |
| BASE-03 | External-call timeouts | The API contract documents the principal request limits. Coverage of every external call remains to be verified. |
| BASE-04 | Version in the CLI or health response | Package version is pinned. The health response reports status only, and the CLI has no version switch. |
| BASE-05 | Logs with level and context | Service logs carry levels and context. Runs carry request context. A structured log contract remains open. |
| BASE-06 | Input size and rate limits | Input caps and workload limits exist. A general request rate limit remains open. |
| BASE-07 | Secrets stay out of code and logs | The repo ignores local configuration. Saturn masks known secrets and disables URL access logs. Masking has limits. |
| BASE-08 | Dependency alerts | The repository defines dependency update checks. Hosted alerts and update runs require separate verification. |
| BASE-09 | Troubleshooting | The [README](../README.md#troubleshooting) lists common failures and next steps. |
| BASE-10 | Journey metrics | Runs record timing and outcomes. Benchmarks report workflow rate, errors, and duration. |
| BASE-11 | Retry and graceful degradation | Model calls can fall back to code or abstain. A common backoff policy for all external calls remains open. |

## Model baseline status

| ID | Requirement | Current evidence or gap |
|---|---|---|
| AI-01 | One model call boundary | The service routes model calls through its gateway. |
| AI-02 | Record model, prompt version, and parameters | Traces record model calls and available inputs. A separate prompt-version field remains open. |
| AI-03 | Trace input sections and tool activity | Runs record model calls, tool activity, and bounded payload evidence. Complete token counts by input section are unverified. |
| AI-04 | Validate structured model output | The gateway and task contracts validate structured replies before use. |
| AI-05 | Timeout, retry, and fallback | Timeouts, a schema correction retry, and safe fallback paths exist. General retry backoff remains open. |
| AI-06 | Token and cost budgets | Output, step, and timeout budgets bound work. A currency-denominated request cap remains open. |
| AI-07 | Treat model and tool input as untrusted | Tool constraints, output validation, and citation review limit what model output can do. |
| AI-08 | Validate model output before storing it | Code validates schema and claim support before use. Model output cannot grant access or edit policy. |
| AI-09 | Redact sensitive trace content | The [security contract](SECURITY.md) describes redaction and its limits. |
| AI-10 | Golden dataset and component evaluations | One corpus and component checks exist. Independent review remains open. |
| AI-11 | Quality, cost, and correction thresholds | The benchmark records quality and performance. Final model quality and cost gates require independent review and owner approval. |

## Releases and open decisions

| Release | Scope | Risk to verify |
|---|---|---|
| v0.1.0 | Local setup, controlled tools, retained evidence, optional worker, dashboard, and CLI | Scope enforcement and reliable evidence retrieval |
| Unreleased | Linux startup through stdio and repository workflow updates | Concurrent client startup and clean setup on supported platforms |

| Decision | Current position |
|---|---|
| Risk tier | Confirm the project tier before applying new phase or release gates. |
| Backup policy | Confirm backup frequency, retention, offsite copies, encryption, and maximum acceptable loss and restore time. |
| Performance and model quality | Review the provisional corpus and measurements before approving new targets. |
| Baseline gaps | Accept documented exceptions or schedule changes. The rows above record gaps without waiving them. |
