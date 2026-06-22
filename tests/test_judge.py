import io
import os
import tempfile
import textwrap
import unittest
from contextlib import redirect_stdout

from robot_judge import (
    ENV_WORLD_SAVE,
    extract_actions_from_output,
    parse_expected_state,
    run_robot_judge,
    simulate_robot,
    world_config,
)


class RobotJudgeTests(unittest.TestCase):
    def test_run_robot_judge_emits_replayable_actions(self):
        user_code = textwrap.dedent(
            """
            from robot import Robot, World

            world = World(width=3, height=3)
            robot = Robot(position=(0, 0), direction="R")
            world.add_piece(robot)
            robot.move()
            robot.turn_left()
            """
        )

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "User.py")
            with open(path, "w", encoding="utf-8") as fp:
                fp.write(user_code)

            output = io.StringIO()
            with redirect_stdout(output):
                run_robot_judge(path=path)

        actions = extract_actions_from_output(output.getvalue())
        self.assertEqual([action["action"] for action in actions], ["move", "turn_left"])
        self.assertEqual(simulate_robot(actions), (1, 0, "U"))

    def test_parse_expected_state(self):
        self.assertEqual(parse_expected_state("3 4 L"), (3, 4, "L"))

    def test_world_config_restores_previous_env(self):
        previous = os.environ.get(ENV_WORLD_SAVE)
        os.environ[ENV_WORLD_SAVE] = "before.json"

        with world_config("during.json"):
            self.assertEqual(os.environ.get(ENV_WORLD_SAVE), "during.json")

        self.assertEqual(os.environ.get(ENV_WORLD_SAVE), "before.json")
        if previous is None:
            os.environ.pop(ENV_WORLD_SAVE, None)
        else:
            os.environ[ENV_WORLD_SAVE] = previous


if __name__ == "__main__":
    unittest.main()
