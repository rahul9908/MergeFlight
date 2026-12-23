# MergeFlight

**Public beta · Run pull requests in disposable local sandboxes before you merge.**

[Download the latest beta](https://github.com/rahul9908/MergeFlight/releases) · [Try the real demo pull request](https://github.com/rahul9908/mergeflight-revenue-demo/pull/1)


Local GitHub pull-request verification workspace. Start with a real repository or PR URL. The application contains no bundled repositories, recordings or seeded reviews.

## Launch

Requirements are Python 3.10+, Git, GitHub CLI for authenticated access, and Docker Desktop in Linux-container mode. On Windows, **Install prerequisites.cmd** optionally installs missing tools using Windows Package Manager. Double-click **Start MergeFlight.cmd** to check tools, offer GitHub web sign-in, prepare missing runtime images and open the workspace. On macOS/Linux, install the same prerequisites and run `python3 bootstrap.py --open`. Use `python bootstrap.py --doctor` for a readiness check.

Paste a PR URL or browse accessible repositories. Select a profile, approve the pinned base and head commits, and run. Compare the results or export the report. Completed reviews are stored locally in SQLite, under the OS user's local MergeProof application-data directory. Run history can be cleared in the UI. To select another storage location, start with `--data-dir PATH`.

## Local AI review agents

An optional three-stage review pipeline uses an installed local Ollama model. Install and start
[Ollama](https://docs.ollama.com/quickstart), then download a local model if needed (for example,
`ollama pull mistral`). When at least one local model is installed, the review configuration
offers an AI review agents selector. Choose a model or turn agents off. Set
`MERGEFLIGHT_OLLAMA_MODEL` to prefer a particular installed model.

- **Code reviewer** reads bounded diffs and small changed source files from the pinned commits
  and identifies a regression hypothesis and test scenario.
- **Check planner** receives the approved check results and candidate metric labels from the
  original browser capture. It selects up to three proposed stability checks. MergeFlight
  compares the measured values in both captures using exact, unique labels; ambiguous or absent
  measurements are unverified. Non-browser profiles still execute their configured test suite
  and provide the results to the agents. The planner suggests a separate future regression scenario when no numeric browser measurements are available.
- **Evidence reviewer** selects consequential measured findings and a constrained next action.
  MergeFlight renders the exact recorded results and a corresponding recommendation.

The review includes live agent status, an AI review tab and an exportable report. Model hypotheses
and proposed invariants are advisory. Review changes in context and use CI to test the final
merge candidate. Local model failure or invalid response leaves the existing sandbox checks intact.
No model is bundled, and the optional hosted gateway does not offer local inference on shared workers.

## Runtime profiles

The pinned repository tree and project manifests suggest a test profile and command. Projects with custom dependencies require a prepared runtime image. The built-in profiles offer repository inventory, Python/JSON syntax, pytest, unittest, Node's native test runner, and a static-site browser check. Projects that require dependencies or other languages can use **Custom runtime**. Enter a trusted, already installed Linux Docker image and an explicit JSON array of command arguments. It must support sleep, tar, and the shell, and permit execution as UID 65534. The source is available inside the container at /tmp/project. Install dependencies in the runtime image ahead of execution. Both revisions use the same resolved image ID. No Docker build, package downloads, host mounts, external networking or GitHub secrets are provided to project code.

**Web app · custom runtime** launches a user-configured server command on port 3000 inside each container. The image must include the application dependencies, Python, and either Chromium plus websocket-client or Playwright Chromium. Enter a page path, expected visible text and optional CSS selector. MergeFlight captures real screenshots from each revision.

Every live run displays the observed stages for both containers and bounded command output as it arrives. Completed reviews show the execution stages and actual container isolation verification. Common token and password patterns are masked on a best-effort basis. Custom command arguments are omitted from persisted review options and must be supplied again for a rerun. Never include secrets in them.

Custom commands report their exit codes; their specific test semantics are determined by the command. Tests and dependencies that cannot be executed are identified as unverified. Inventory and syntax checks do not establish application test results.

For GitHub Enterprise, configure PR_SANDBOX_HOSTS as a comma-separated list of authorized hostnames and authenticate for the relevant host using gh. The GitHub adapter requires repository read access. It never posts comments, merges or modifies repositories. PR metadata and commit SHA are checked before execution. The display uses the first 100 changed files with explicit truncation, and limits committed archives to 64 MiB.

## Operating model

MergeFlight has a default single-user local mode and an optional hosted beta gateway. The controller binds to loopback with origin and request-token validation. Project code runs in disposable, network-disabled containers as a non-root user with resource limits, read-only root filesystem, and no host bind mounts. Images with persistent volume declarations are rejected. Use trusted runtime images and a dedicated VM or worker for untrusted repositories. Docker shares the worker kernel. See [Docker Engine security](https://docs.docker.com/engine/security/).

Review artifacts can include confidential code, logs and screenshots. Store the local application-data directory under the owning OS account. The database is not encrypted by the application. Use OS/device encryption as needed. Changing the GitHub CLI account on the same OS account does not automatically separate prior local review history. Clear or select another data directory when appropriate.

The hosted beta gateway implements GitHub App web authorization with PKCE, secure expiring sessions, per-account review storage and dedicated remote SSH Docker contexts. Each account must be assigned a separate operator-provisioned VM. Arbitrary user-specified worker images are disabled in hosted mode. See [deployment instructions](deploy/DEPLOYMENT.md). Open public signup and unattended cloud worker provisioning are outside the current beta.

See [SECURITY.md](SECURITY.md) for the performed security checks and runtime vulnerability scan results. All four default runtime image scans reported zero high/critical findings at verification time. A clean scan applies only to the scanned image ID and time. Hosted execution requires a matching clean scan from the last seven days. Use a dedicated VM for untrusted code, including browser processes.

## Notes

The workflow compares two specific revisions independently; it does not compute or test a prospective merge commit. A green result is evidence only for the selected checks. Source access and test behavior depend on the repository's authorization and runtime compatibility.

API source: [GitHub pull request REST API](https://docs.github.com/en/rest/pulls/pulls).

Interface references: [GitHub Primer layout](https://primer.style/product/components/page-layout/), [Primer data tables](https://primer.style/product/components/data-table/), and [Vercel deployment logs](https://vercel.com/docs/logs). The interface uses MIT-licensed Primer Octicons 19.44.0, with the license included in `licenses/primer-octicons-LICENSE.txt`.
