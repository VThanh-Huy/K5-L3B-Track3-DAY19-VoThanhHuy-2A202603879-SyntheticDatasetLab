"""Reference correctness and adversarial verifier checks; no model calls."""

import unittest

from warehouse.environment import Task, Warehouse, reset, solve, verify


class EnvironmentTests(unittest.TestCase):
    def setUp(self):
        self.task = Task(0, ("SGP", ".#.", "..."), 12)

    def test_goal_before_package_does_not_finish(self):
        self.assertFalse(verify(self.task, ["RIGHT"])["pass"])
        self.assertTrue(verify(self.task, ["RIGHT", "RIGHT", "LEFT"])["pass"])

    def test_collecting_package_without_returning_to_goal_fails(self):
        result = verify(self.task, ["RIGHT", "RIGHT"])
        self.assertEqual(result["reason"], "goal_not_reached")

    def test_fake_success_and_bad_types_fail(self):
        for actions in ({"success": True}, "RIGHT", None, 42):
            self.assertFalse(verify(self.task, actions)["pass"])
        for action in ("TELEPORT", "right", {}, [], True, 1, None):
            self.assertEqual(verify(self.task, [action])["reason"], "invalid_action")

    def test_wall_and_out_of_bounds_fail(self):
        for actions in (["UP"], ["RIGHT", "DOWN"]):
            self.assertEqual(verify(self.task, actions)["reason"], "blocked_or_out_of_bounds")

    def test_empty_overlong_and_trailing_actions_fail(self):
        self.assertFalse(verify(self.task, [])["pass"])
        self.assertEqual(verify(self.task, ["RIGHT"] * 13)["reason"], "step_limit")
        self.assertEqual(verify(self.task, ["RIGHT", "RIGHT", "LEFT", "LEFT"])["reason"],
                         "already_finished")

    def test_invalid_step_does_not_mutate_state(self):
        env = Warehouse(self.task)
        env.step("UP")
        self.assertEqual((env.position, env.steps, env.has_package), ((0, 0), 0, False))

    def test_unreachable_reference(self):
        self.assertIsNone(solve(Task(0, ("S#P", "###", "G.."), 20)))

    def test_reference_is_shortest_on_known_task(self):
        self.assertEqual(solve(self.task), ["RIGHT", "RIGHT", "LEFT"])

    def test_seed_reproducibility_and_reference_replay(self):
        for seed in range(100):
            with self.subTest(seed=seed):
                task = reset(seed).task
                self.assertEqual(task, reset(seed).task)
                self.assertTrue(verify(task, solve(task))["pass"])


if __name__ == "__main__":
    unittest.main()
