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