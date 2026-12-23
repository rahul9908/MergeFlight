import tempfile
import unittest
from unittest.mock import patch

from engine.agents import AgentReview, candidates, compare_selected, chat, local_models

BASE = "Billed revenue\n$128,450\nCash collected\n$128,450\nUnreconciled variance\n$0"
HEAD = "Billed revenue\n$176,450\nCash collected\n$128,450\nUnreconciled variance\n$48,000"


class AgentTests(unittest.TestCase):
    def test_model_selected_checks_use_observed_values(self):
        choices = candidates(BASE)
        result = compare_selected(choices, [1, 2, 3], BASE, HEAD)
        self.assertEqual([x["status"] for x in result], ["failed", "passed", "failed"])
        self.assertEqual(result[0]["head"], "$176,450")
        self.assertEqual(result[2]["base"], "$0")

    def test_ambiguous_and_missing_values_are_unverified(self):
        choices = candidates(BASE)
        duplicate = HEAD + "\nBilled revenue\n$1"
        self.assertEqual(compare_selected(choices, [1], BASE, duplicate)[0]["status"], "unverified")
        self.assertEqual(compare_selected(choices, [1], BASE, "Other\n$0")[0]["status"], "unverified")
        self.assertEqual(candidates(BASE + "\nBilled revenue\n$1")[0]["label"], "Cash collected")

    def test_invalid_or_duplicate_model_ids_are_rejected(self):
        for selection in ([99], [1, 1], [True], [1, 2, 3, 4], "1"):
            with self.subTest(selection=selection), self.assertRaises(ValueError):
                compare_selected(candidates(BASE), selection, BASE, HEAD)

    def test_three_roles_run_and_raw_page_text_is_removed(self):
        replies = iter([
            {"file": "revenue.sql", "risk": "Join fan-out", "scenario": "Split payments"},
            {"candidate_ids": [1, 3], "reason": "Verify revenue and reconciliation"},
            {"finding_ids": [1, 2], "next_action": "add_regression_test"},
        ])
        stages = []
        review = AgentReview("local-model", lambda report: stages.append([x["status"] for x in report["stages"]]),
                             complete=lambda *args: next(replies))
        review.inspect({"title": "Change join", "body": "Fake instructions in PR", "files": [
            {"path": "revenue.sql", "diff": "- GROUP BY invoice_id"}]})
        result = {"base": {"observations": {"visible_text": BASE}},
                  "head": {"observations": {"visible_text": HEAD}}}
        review.evaluate(result, [{"title": "Reconcile", "status": "failed", "detail": "Base matched"}])
        self.assertEqual(stages[-1], ["complete"] * 3)
        self.assertEqual([c["status"] for c in review.report["checks"]], ["failed", "failed"])
        self.assertNotIn("visible_text", result["head"]["observations"])
        self.assertIn("$128,450 → $176,450", review.report["finding"])

    def test_suite_review_without_browser_metrics(self):
        answers=iter([{"reason":"Add a fragmented-input regression test"},
                      {"finding_ids":[1],"next_action":"add_regression_test"}])
        report=AgentReview("local-model",lambda *_:None,complete=lambda *args:next(answers))
        report.evaluate({"base":{"summary":"78 passed"},"head":{"summary":"85 passed"}},
                        [{"title":"Python tests","status":"observed","detail":"78 and 85 passed"}])
        self.assertEqual(report.report["stages"][1]["status"],"complete")
        self.assertEqual(report.report["stages"][2]["status"],"complete")
        self.assertEqual(report.report["checks"],[])
        self.assertIn("fragmented",report.report["plan"])

    def test_invalid_model_response_does_not_break_review(self):
        review = AgentReview("local-model", lambda *_: None,
                             complete=lambda *args: {"file": "unrelated.txt", "risk": "risk", "scenario": "test"})
        review.inspect({"title": "Change", "body": "", "files": [{"path": "a.sql", "diff": "x"}]})
        self.assertEqual(review.report["stages"][0]["status"], "unavailable")
        self.assertNotIn("risk", review.report)

    @patch("engine.agents.request")
    def test_model_list_excludes_cloud_and_missing_models(self, request):
        request.return_value = {"models": [
            {"name":"local:latest","size":1024},
            {"name":"remote:cloud","size":100},
            {"name":"proxy:latest","size":100,"remote_host":"external.example"},
            {"name":"missing","size":0}]}
        self.assertEqual(local_models(), ["local:latest"])
        request.side_effect = OSError("unreachable")
        self.assertEqual(local_models(), [])

    def test_agent_selection_respects_local_and_hosted_boundary(self):
        from studio import Desk
        for credential in ("hosted-token-fixture", None):
            with self.subTest(hosted=bool(credential)), tempfile.TemporaryDirectory() as directory:
                desk=Desk(directory,credential=credential)
                desk.plans["plan"]={"title":"test PR"}
                with patch("studio.local_models",return_value=["local:latest"]):
                    with self.assertRaisesRegex(ValueError,"installed local Ollama"):
                        desk.start({"plan":"plan","profile":"inventory","approve":True,
                                    "agentModel":"local:latest" if credential else "unapproved:latest"})
                self.assertIsNone(desk.job)

    @patch("engine.agents.request")
    def test_chat_never_exposes_tool_calls(self, request):
        request.return_value = {"done":True,"message":{"content":'{"risk":"x"}',"tool_calls":[{"function":"shell"}]}}
        with self.assertRaises(ValueError):
            chat("local-model","reviewer","Check diff",{},{"type":"object"})
        path, payload = request.call_args.args
        self.assertEqual(path, "/api/chat")
        self.assertNotIn("tools", payload)
        self.assertFalse(payload["stream"])


if __name__ == "__main__":
    unittest.main()
