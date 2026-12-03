# Design experiments

A spike is a short experiment that answers one design question before implementation. This index retains observations from earlier experiments. Current checks have their own results.

| Experiment | Question | Observed result | Decision |
|---|---|---|---|
| Codex interface table | Can the configuration writer preserve interface settings outside Saturn's managed block? | Passed on Linux with Codex CLI 0.163.0. Four synthetic registrations retained unrelated settings through reconnect and removal | Keep interface settings outside the managed block. The experiment made no live configuration changes |
| Ollama compatibility | Can Saturn discover, call, and unload a worker through Ollama? | Passed with Ollama 0.40.12 and `qwen3:1.7b`. Discovery, structured output, loaded state, and unloading worked | Verify the connection separately from worker quality. The experiment did not establish reliable citation review |
| Internal timing | Can the public MCP request context tie each tool call to its HTTP send window? | Passed with MCP 2.3. Four concurrent real HTTP calls kept separate request state and ordered report export after the final send | Bind measurements through public request context. Check cancellation, export failures, and limits separately |

| Contract | Architecture link |
|---|---|
| Codex configuration | [Managed block preview](../docs/architecture/index.html#saturn.service.control.connect.preview.connect_codex_block) |
| Ollama | [Provider selection](../docs/architecture/index.html#saturn.service.model.provider.provider_ollama) |
| Internal timing | [Request timing](../docs/architecture/index.html#in:saturn.service.evidence.timing) |

For a new experiment, record one question, a measurable pass condition, the environment, the result, and the decision. Keep output under the experiment's ignored `out/` directory.
