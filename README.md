# MergeFlight

Run a GitHub pull request and its base commit in separate local containers. Compare the same browser check or test suite on both versions before you decide what to merge.

[Replay the example](#reproduce-the-regression) · [Review your own PR](#review-your-own-pr) · [How the agents work](#what-the-model-can-decide) · [CI runs](https://github.com/rahul9908/MergeFlight/actions/workflows/verify.yml)

## A SQL change added $48,000 to a dashboard

The [demo PR](https://github.com/rahul9908/mergeflight-revenue-demo/pull/1/files) exposes individual payments. The page still loads. One invoice now appears twice.

[![MergeFlight showing the same accounting dashboard on the base and PR. The reconciliation check fails only on the PR.](docs/review.png)](docs/review.png)

| Chromium measurement | Base · `361ae3c` | PR · `0d1eb46` |
| --- | ---: | ---: |
| Billed revenue | $128,450 | **$176,450** |
| Cash collected | $128,450 | $128,450 |
| Unreconciled variance | $0 | **$48,000** |

The synthetic ledger has a $48,000 invoice paid in two installments, $30,000 and $18,000. The query used to group the payments before joining them to invoices.

```diff
- SELECT invoice_id, SUM(amount_cents) AS paid_cents
+ SELECT invoice_id, amount_cents AS paid_cents
  FROM payments
- GROUP BY invoice_id
```

The join now returns two rows for that invoice. Summing the payments still gives $48,000. Summing the invoice column gives $96,000. A test that checks only cash collected would pass.

**Review decision** — Request changes. Aggregate payments by invoice before the join and add a test for an invoice paid in parts.

## Reproduce the regression

Use Python 3.10+, Git, the GitHub CLI and Docker with Linux containers. Start Docker first. Use `python3` where your system requires it.

```sh
git clone https://github.com/rahul9908/MergeFlight.git
cd MergeFlight
python bootstrap.py --prepare
python -m examples.revenue
```

`bootstrap.py --prepare` builds missing runtime images. The [replay](examples/revenue.py) checks both full commit IDs before running the demo. It opens both pages in Chromium, checks for “All accounts reconciled” and reads the three metrics above. It uses fixed labels so you can repeat the check without a model or API key for inference.

A successful replay reports **failed, passed, failed** for the three comparisons and exits zero. The regression is the expected result. A different revision or unexpected measurement stops the replay.

<details>
<summary>Run the same comparison in the desktop workspace</summary>

Open [PR #1](https://github.com/rahul9908/mergeflight-revenue-demo/pull/1) in MergeFlight and choose these settings.

| Setting | Value |
| --- | --- |
| Profile | Web app · custom runtime |
| Local image | `mergeflight-browser:3` |
| Command arguments | `["python", "server.py"]` |
| Page path | `/` |
| Expected text | `All accounts reconciled` |
| AI review agents | Optional local model |

The text check works without a model. A model can suggest additional checks. Its selection may vary between runs.

</details>

## Review your own PR

1. Run `python bootstrap.py --open` or double-click **Start MergeFlight.cmd** on Windows. Run `python bootstrap.py --doctor` to diagnose missing tools.
2. Paste the PR URL. Check the two revisions and select a compatible runtime. Prepare dependencies in the image before running the review.
3. Approve the run. Compare the evidence, then export the report or return to it in **Run history**.

MergeFlight reads GitHub data and leaves the merge decision to you. It tests two commits independently. Your CI should still test the final merge candidate. For untrusted code, use a dedicated VM. Containers share the worker kernel.

## What the model can decide

| Stage | Responsibility |
| --- | --- |
| Code reviewer | Reads a bounded diff and proposes a failure scenario. |
| Check planner | Chooses up to three numeric labels observed on the base page. For a test suite it can suggest another test. |
| Evidence reviewer | Selects findings from the recorded checks and suggests a next step. |

[Python compares the captured values](engine/agents.py). A model cannot supply its own measurements, execute a command or merge the PR. A missing, ambiguous or nonnumeric value is marked **unverified**. Display values are compared as text, so even a formatting change can trigger a difference worth reviewing.

## Engineering notes

- [Setup, profiles, local models and deployment](docs/guide.md)
- [GitHub revision lookup](engine/github.py) · [Sandbox execution](engine/execution.py) · [Browser capture](engine/browser_cdp.py)
- [Security and isolation limits](SECURITY.md) · [Hosted beta](deploy/DEPLOYMENT.md)
- Run `python -m unittest discover -s tests` and `node --check studio/app.js` for local checks.
