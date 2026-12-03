# Saturn dashboard

The dashboard configures local access and explains what Saturn did for each tool call. It uses Svelte, TypeScript, Vite, and Vitest.

## Development

1. Set up the checkout using the [project setup](../../README.md#quick-start).
2. Start the Saturn service in one terminal.
3. Run `npm run dev` from this folder in another terminal.
4. Open `http://localhost:5173`.

| Task | Command or setting |
|---|---|
| Type and Svelte checks | `npm run check` |
| Unit tests | `npm test` |
| Production bundle | `npm run build` |
| Default service address | Vite proxies `/api` to `http://127.0.0.1:9000` |
| Alternate service address | Set `API_PROXY` before starting Vite |

The production bundle goes into `dist/`. The Saturn service serves it at `/`. Follow the [testing guide](../../README.md#testing) for integration checks.

## Screens

| Screen | Task | Link |
|---|---|---|
| Overview | Finish setup. Review savings and failures for a period | `#/` |
| Runs | Filter calls and inspect their request, policy, timing, and response | `#/runs`, `#/runs/<id>` |
| Changes | Filter the audit log by kind | `#/changes` |
| Artifacts | Read stored output by page | `#/artifacts`, `#/artifacts/<id>` |
| Model | Check model availability and usage | `#/model` |
| Connections | Configure harnesses, permission limits, and client installations | `#/connections` |
| Settings | Change the model and limits. Inspect policy or change appearance | `#/settings/model`, `#/settings/commands`, `#/settings/appearance` |

| Condition | Behavior |
|---|---|
| First fetch or refresh error | Show a loading state first. Keep the last data and mark it stale after a refresh failure |
| Hidden page | Pause polling. Refresh when the page becomes visible |
| Model unavailable | Show the status and use the service's code-based fallback where available |
| Invalid configuration | Show the error and keep the last valid settings or policy |
| Client installation | Preview file changes before applying them |
| Policy check | Show the deciding rule without running the command |

## Frontend conventions

| Area | Convention |
|---|---|
| Navigation | Use labelled sidebar items on wide screens and a tab bar on narrow screens |
| Detail views | Let the list fill the panel until an item is selected. Keep long results readable |
| Disclosure | Keep uncommon settings and evidence one step away |
| Charts | Use labelled series, keyboard inspection, and a table alternative. Do not rely on colour alone |
| Motion | Respect reduced-motion preferences |
| Screen logic | Put reusable calculations and decision logic in TypeScript modules with unit tests |
| Refresh | Use the shared resource controller. Keep one request active per resource |

See the [checked architecture model](../../docs/architecture/index.html) for frontend file responsibilities and dependencies.
