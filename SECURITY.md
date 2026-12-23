# Security verification and release boundaries

## Verified controls

- Loopback-only controller, exact host/origin verification, constant-time request-token comparison, JSON-only API requests, and same-origin fetch metadata.
- Content Security Policy, no-store responses, no embedding, same-origin resource policy, and disabled unnecessary browser permissions.
- Image IDs resolved and pinned before paired execution. Images declaring persistent volumes are rejected.
- The runner inspects each actual container before source extraction and refuses to run if eight required controls are missing: disabled external networking, read-only root, non-root identity, dropped capabilities, no privilege escalation, no host or persistent volume mounts, memory/CPU/process limits, and disabled privileged mode.
- Temporary container removal, bounded output, token-pattern masking, no host GitHub credential injection, and no secret arguments stored in review configuration.
- SQLite persistence, parameterized statements, and tests for invalid custom runtime and off-host browser paths.

## Local agent review boundary

The optional review pipeline calls installed local Ollama models through the fixed loopback API;
it rejects cloud model tags, redirects, environment proxies, and hosted-user agent requests.
No agent receives a shell, repository write access, GitHub tokens, Docker credentials, arbitrary
URLs, or command-execution tools. Repository diffs and page text are untrusted inputs. The
model proposes hypotheses and selects bounded IDs from observed base metrics. The controller
validates identifiers and computes comparison outcomes itself, then renders evidence from
actual measurements. Unknown or ambiguous labels cannot be marked as passed. Full visible
page text is temporary and removed before storing the run; only selected evidence remains.
Local-model errors are reported as unavailable. Any local model or inference server must be
trusted by the workstation owner. Model outputs cannot approve or merge a PR.

## Runtime vulnerability scans

Docker Scout high/critical scan on December 22, 2026. The previous Python test image returned 13 high/critical findings. Refreshed minimal Alpine images and removal of the unused Node package manager reduced the selected non-browser profiles to zero high/critical findings at scan time. The default browser image now uses Alpine Chromium and a minimal CDP evidence collector. The previously flagged Debian browser image is no longer a built-in profile.

| Built-in image | Critical | High |
| --- | ---: | ---: |
| mergeproof-python:3 | 0 | 0 |
| mergeproof-py:3 | 0 | 0 |
| mergeproof-node:4 | 0 | 0 |
| mergeflight-browser:3 | 0 | 0 |

The previous Debian browser image had 2 critical and 10 high findings without available fixes. The replacement scan on December 23, 2026 returned zero high/critical findings. These severity-filtered snapshots cannot establish absence of vulnerabilities. Chromium still executes inside a restricted container with an outer worker isolation boundary. Hosted code requires a matching clean scan younger than seven days. Use `python audit_runtimes.py --context WORKER` to scan exact images on a configured remote worker.

## Hosted beta controls

The gateway supports GitHub App web authorization using one-time state bound to a Secure HttpOnly cookie and PKCE. User tokens are held in memory, scoped through GitHub App permissions and not persisted. Sessions expire. Each approved GitHub numeric account ID is mapped to its own remote SSH Docker context and separate history directory; local Docker fallback, shared worker endpoints, arbitrary hosted custom images and unscanned or stale runtime images are rejected. The gateway binds to loopback behind an HTTPS reverse proxy. Fresh access checks protect retrieval of private review artifacts.

A dedicated worker VM and HTTPS endpoint must be provisioned by the operator. The current hosted verification uses mocked authorization/session creation and real HTTP tenant-boundary checks. A real GitHub App OAuth exchange and remote cloud worker were not tested because registered credentials and cloud infrastructure are not configured. Public self-service worker provisioning, independent penetration testing, rate-limiting/monitoring infrastructure and retention/backup policies remain release requirements.

## Live validation

Real GitHub PR execution was verified using Python tests, a custom Node command, and a custom Chromium-based web runtime. No verification project or test recording is seeded in the product. Tests verified origin/token rejection, content type validation, responsive widths, real container isolation checks, and persistence in a separate local verification workspace.

## References

- [Docker security](https://docs.docker.com/engine/security/)
- [Docker run controls](https://docs.docker.com/reference/cli/docker/container/run/)
- [OWASP CSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [OWASP logging guidance](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
