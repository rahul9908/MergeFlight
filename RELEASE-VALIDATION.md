# Release verification

## Completed

- Fresh extraction of the release archive into a new Windows directory, workstation readiness check, and all eleven unit/integration tests.
- The same eleven tests executed in an isolated Linux Python container using the extracted release.
- Live review from the fresh Windows workspace against a real open-source HTTP library PR. Manifest discovery automatically selected pytest; the base reported 78 passing tests and the PR reported 85.
- Real Alpine Chromium run with two screenshots for each revision, visible-text verification, and zero detected critical/high findings in the scanned browser image.
- All six built-in test profiles available. Exact current Python, pytest, Node and Chromium images returned zero high/critical findings in Docker Scout scans.
- Mock GitHub App user-session tests, HTTPS-only configuration checks, one-time state, CSRF rejection, tenant history isolation, distinct remote worker assignment and stale runtime audit rejection.

## Remaining external verification

Fresh installations and the full browser sandbox demo have also passed GitHub-hosted Windows and Linux runner verification. A separate physical developer workstation, registered GitHub App, public domain or remote VM account has not been provided. The hosted gateway and worker routing were tested with local fixtures; a genuine GitHub App OAuth callback and two independent remote cloud worker VMs require operator provisioning. Automatic runtime suggestions rely on manifests; projects with dependencies need a compatible, trusted, prebuilt toolchain. Unrestricted public signup and production penetration/load testing are still separate work.

## Public beta demo

Real public demo PR: https://github.com/rahul9908/mergeflight-pipeline-demo/pull/1. Base displayed Revenue aggregation; PR omitted it. Both containers cleaned up and eight isolation controls were verified. Browser replay now pairs matching visible-text checks independent of pass/fail labels.

Independent CI: Windows and Linux unit tests, fresh browser runtime build, a real pull request regression, evidence capture and cleanup all passed in [the previous verification run](https://github.com/rahul9908/mergeflight-review/actions/runs/51250432264).

## Agent-assisted beta verification

- All twenty automated tests passed, including structured model output validation, cloud-tag
  exclusion, unknown/duplicate candidate rejection, ambiguous labels, model failure and temporary
  browser-text disposal.
- Live, end-to-end local inference with Mistral through Ollama on the synthetic
  [revenue reconciliation PR](https://github.com/rahul9908/mergeflight-revenue-demo/pull/1).
  All three review roles completed. The planner selected billed revenue, cash collected and
  unreconciled variance. The sandbox comparison observed $128,450 → $176,450, $128,450 → $128,450,
  and $0 → $48,000 respectively. The configured text check and two additional stability
  checks failed; cash collected passed. Eight container controls were verified, the containers
  were removed, and full visible page text was absent from persisted history.
- Model-generated hypotheses and proposed stability checks are advisory; evidence findings
  are formatted from independently measured results. Hosted agents remain disabled pending
  dedicated inference and worker provisioning.

- Additional real code-only PR validation on [h11 PR #236](https://github.com/python-hyper/h11/pull/236):
  original suite 78 passing tests, proposed suite 85 passing tests. All three local agent roles
  completed, no browser assertions were fabricated, and worker isolation passed. The check
  planner suggested a follow-up test scenario rather than claiming it had been executed.
