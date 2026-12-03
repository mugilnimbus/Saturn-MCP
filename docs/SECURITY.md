# Security

Saturn is a local administration tool. Keep its service and model server on loopback, the network interface for the same computer. Saturn runs approved commands under the developer's operating-system account.

## Trust boundaries

| Boundary | Control | Limit |
|---|---|---|
| Model Context Protocol (MCP) | Require one bearer header for each request. Require an active harness and an allowed tool | A harness identifies and limits a client. Harnesses share stored outputs and traces |
| Workspace and file reads | Apply the policy and harness folder limits. Refuse known credential files. Limit an individual file read to 5 MB | These checks apply at the Saturn interface |
| Commands | Validate the argument list, contained paths, and credential-file rules. Apply deny rules before allow rules and the preset | Allowed tests and builds can execute project code with the developer's permissions |
| Shell hooks | Require an active harness with hooks enabled. Enforce tool permissions and the prior MCP contact condition | Hooks are optional. A failed hook lets the client continue. `SATURN_DIRECT=1` bypasses redirection |
| Connections dashboard API | Require a loopback peer, check origin and fetch-site information, and require a custom header for writes | These checks protect the local browser interface. A process running locally can still call the API |
| Settings and model test API | Refuse a foreign browser origin on writes | There is no separate dashboard user account |
| Model worker | Use constrained tools and validate structured output. Recheck each model claim against its cited text | A model can still accept an unsupported claim or reject a supported claim |
| Operating system and local storage | Use the developer's account and its file permissions | Saturn provides no operating-system sandbox, per-harness storage isolation, or encryption at rest |

Saturn has no built-in accounts, OAuth, TLS, or remote administration. The [API contracts](API.md) define the exact checks for each interface.

## Threats and verification

| Threat | Control to verify | Remaining limit |
|---|---|---|
| Spoofing: impersonate a harness | Reject missing, duplicate, expired, disabled, or revoked credentials | A valid bearer token grants that harness's access |
| Tampering: change policy, configuration, or client files | Validate input. Keep the last valid configuration. Preview client changes and restore completed writes on installation failure | A process with write access to local files can edit them. Recovery covers application errors |
| Repudiation: dispute an action | Record administrative events with an actor, target, action, and outcome. Record tool runs and their deciding policy rules | The local audit store is not a tamper-proof log |
| Information disclosure: expose credentials or traces | Mask the configured key and recognised credential shapes. Refuse known credential files. Disable URL access logs in the launcher | Masking cannot recognise every secret. Trusted local processes can read shared traces |
| Denial of service: exhaust time or storage | Bound command execution and capture. Time out caller-selected regular expressions. Bound hook bodies and expire stored output | A local process can still consume resources outside Saturn |
| Elevation of privilege: widen the caller's access | Check harness permissions and path limits at the service. Refuse known unsafe command forms. Require confirmation for interactive policy widening | Permitted commands run with the developer's privileges, outside the client's sandbox |

See [verification strategy](ARCHITECTURE.md#verification-strategy) for the corresponding checks.

## Command policy

| Order | Rule |
|---|---|
| 1. Guards | Use one argument list without a shell. Check paths against the call's folder and refuse known credential files |
| 2. Deny rules | Apply the global deny rules, then the harness's deny rules |
| 3. Allow rules | Apply the owner's allow rules inside the same guards |
| 4. Preset | `standard` allows recognised tests, builds, check-mode linters, and read-only inspection. `open` allows commands that pass the guards and deny rules |

The standard preset refuses source-writing flags, dependency installation, Git ref changes, and unrecognised project commands. Saturn runs `uv` without syncing. Cargo and Go run offline.

A client's permission mode controls whether it asks before a tool call. Saturn applies the same server-side policy in every client permission mode.

## Credentials and administrative changes

| Item | Handling |
|---|---|
| Token creation | Generate a token from 32 random bytes. Store its SHA-256 hash in the access store |
| Local client startup | Keep the plaintext token in `credentials/<handle>.token` in the Saturn home. The client registration names only the handle |
| Token file permissions | Restrict access to the owner where the platform supports it. On Windows, inherit the user profile's permissions |
| Token in an API response | Return it only on creation and rotation, with `no-store`. Omit it from lists and errors |
| Rotation or revocation | Rotation replaces the token and its file. Revocation is permanent and removes the file |
| Terminal approval | Creating a harness, writing a client configuration, or widening policy requires an interactive confirmation |
| Dashboard approval | Apply client file changes only after preview and confirmation. Verify the [installation recovery contract](API.md#client-configuration-owner-saturn-service-written-into-the-clients-files) before changing this flow |
| Manual edits | Record a valid settings or policy change when the service detects it. Keep the last good revision if validation fails |

Keep the Saturn home, its model server key, and client configuration backups out of version control.

## Evidence and bounds

| Control | Limit |
|---|---|
| Full request, response, and model bodies | Retain masked bodies for 48 hours. Cap each at 2 MB. Serve them through local administration interfaces |
| File reads and hook requests | Refuse individual file reads above 5 MB. Stop counting a streamed hook request once it exceeds 8 MB |
| Regular expressions | Run caller-selected expressions in a separate process with a one-second deadline |
| Artifact expiry | Check expiry on every read |
| Citation review | Check that cited lines exist. Keep model claims only when review explicitly accepts them |
| Model ownership | Unload models Saturn owns. Retry a failed unload at idle and shutdown |

Keep secrets out of ordinary files and command arguments. Masking protects against recognised patterns.
