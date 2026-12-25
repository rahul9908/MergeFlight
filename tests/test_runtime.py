import unittest

from bootstrap import RUNTIMES
from engine.agents import candidates, compare_selected
from review import docker_cmd


class RuntimeTests(unittest.TestCase):
    def test_builtins_resolve_in_the_selected_context(self):
        for tag, _ in RUNTIMES:
            self.assertEqual(
                docker_cmd("worker", "image", "inspect", tag, "--format", "{{.Id}}"),
                ["docker", "--context", "worker", "image", "inspect",
                 "docker.io/library/" + tag, "--format", "{{.Id}}"])

    def test_custom_and_pinned_references_are_unchanged(self):
        for tag in ("team/web:2", "sha256:" + "a" * 64, "custom:latest"):
            self.assertEqual(docker_cmd(None, "image", "inspect", tag)[-1], tag)

    def test_missing_metric_is_not_a_regression(self):
        before = "Billed revenue\n$750\nCash collected\n$750"
        for value in ("", "Loading", "N/A", "Pending 2 payments"):
            after = f"Billed revenue\n{value}\nCash collected\n$750"
            first, second = compare_selected(candidates(before), [1, 2], before, after)
            self.assertEqual(first["status"], "unverified")
            self.assertIsNone(first["head"])
            self.assertEqual(second["status"], "passed")
