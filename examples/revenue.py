"""Replay one pinned, synthetic PR and check what Chromium actually displayed."""
import tempfile

from engine.agents import candidates, compare_selected
from engine.execution import run_pair
from engine.github import fetch, lookup

URL = "https://github.com/rahul9908/mergeflight-revenue-demo/pull/1"
REVISIONS = ("361ae3c10f565cccecfe54f886552f3703de8a32",
             "0d1eb46f4cbf35f98feba39646e2bbbde9218e87")
EXPECTED = {
    "Billed revenue": ("$128,450", "$176,450", "failed"),
    "Cash collected": ("$128,450", "$128,450", "passed"),
    "Unreconciled variance": ("$0", "$48,000", "failed"),
}


def verify(result):
    base, head = (result[side]["observations"] for side in ("base", "head"))
    if base.get("matched") is not True or head.get("matched") is not False:
        raise RuntimeError("Expected the reconciliation message only on the base revision.")
    before, after = base["visible_text"], head["visible_text"]
    choices = candidates(before)
    ids = [item["id"] for item in choices if item["label"] in EXPECTED]
    checks = compare_selected(choices, ids, before, after)
    measured = {c["label"]: (c["base"], c["head"], c["status"]) for c in checks}
    if measured != EXPECTED:
        raise RuntimeError(f"Unexpected dashboard readings: {measured!r}")
    return measured


def main():
    meta = lookup(URL)
    if (meta["base"], meta["head"]) != REVISIONS:
        raise SystemExit("The demo PR changed. Review both revisions before updating the pins.")
    options = dict(capture_metrics=True, profile="custom-browser", image="mergeflight-browser:3",
                   args=["python", "server.py"], path="/", selector="",
                   text="All accounts reconciled")
    with tempfile.TemporaryDirectory() as folder:
        fetch(meta, folder)
        result = run_pair(folder, meta, options, print, lambda box: None,
                          lambda *args, **kwargs: None)
    for label, (old, new, status) in verify(result).items():
        print(f"{label:25} {old:>10} -> {new:>10}  {status}")
    print("Reproduced the regression. One split invoice inflated billed revenue by $48,000.")


if __name__ == "__main__":
    main()
