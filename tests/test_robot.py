import glob
import os
import sys
import tempfile
import types
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from robot import World, Robot, Beeper, ActionLogger
import jungol_robot.image_output as image_output

try:
    from robot import PillowDrawer
    _PIL_ERROR = None
except Exception as exc:
    PillowDrawer = None
    _PIL_ERROR = exc


class JungolRobotTests(unittest.TestCase):
    def setUp(self):
        if PillowDrawer is None:
            self.skipTest(f'Pillow not available: {_PIL_ERROR}')
        self.logger = ActionLogger(realtime=False)
        self.drawer = PillowDrawer(capture_frames=False, emit_images=False)
        self.world = World(width=3, height=3, drawer=self.drawer, logger=self.logger)
        self.robot = Robot(position=(0, 0), direction='R', beepers=1)
        self.world.add_piece(self.robot)

    def test_set_pause_is_ignored(self):
        self.robot.set_pause(0.1)
        actions = [
            event
            for event in self.logger.get_events()
            if event.get('type') == 'action' and event.get('action') == 'set_pause'
        ]
        self.assertTrue(actions, 'set_pause should log an action')
        self.assertEqual(actions[-1].get('status'), 'ignored')

    def test_move_updates_position_and_logs(self):
        self.robot.move()
        self.assertEqual((self.robot.position.x, self.robot.position.y), (1, 0))
        actions = [
            event
            for event in self.logger.get_events()
            if event.get('type') == 'action' and event.get('action') == 'move'
        ]
        self.assertTrue(actions, 'move should log an action')
        self.assertEqual(actions[-1].get('status'), 'ok')

    def test_images_emit_only_on_interaction(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ['IMG_OUT_DIR'] = tmp
            image_output._OUT_DIR = None
            image_output._LOG_PATH = None
            image_output._SEQ = 0

            drawer = PillowDrawer(capture_frames=False, emit_images=True)
            world = World(width=2, height=2, drawer=drawer, logger=False)
            robot = Robot(position=(0, 0), direction='R')
            world.add_piece(robot)

            def list_images():
                return glob.glob(os.path.join(tmp, 'img_*.json'))

            before = list_images()
            robot.set_trace('blue')
            after_trace = list_images()
            self.assertEqual(len(after_trace), len(before))

            robot.move()
            after_move = list_images()
            self.assertGreater(len(after_move), len(after_trace))
            self.assertTrue(os.path.isfile(os.path.join(tmp, 'images.jsonl')))

    def test_images_emit_to_pyodide_post_message_without_output_dir(self):
        os.environ.pop('IMG_OUT_DIR', None)
        image_output._OUT_DIR = None
        image_output._LOG_PATH = None
        image_output._SEQ = 0
        messages = []
        to_js_calls = []
        js = types.ModuleType('js')
        js.Object = types.SimpleNamespace(fromEntries=lambda entries: dict(entries))
        js.postMessage = messages.append
        pyodide = types.ModuleType('pyodide')
        pyodide_ffi = types.ModuleType('pyodide.ffi')
        pyodide.ffi = pyodide_ffi

        def to_js(value, dict_converter=None):
            to_js_calls.append((value, dict_converter))
            return dict(value)

        pyodide_ffi.to_js = to_js
        previous_js = sys.modules.get('js')
        previous_pyodide = sys.modules.get('pyodide')
        previous_pyodide_ffi = sys.modules.get('pyodide.ffi')
        sys.modules['js'] = js
        sys.modules['pyodide'] = pyodide
        sys.modules['pyodide.ffi'] = pyodide_ffi
        try:
            drawer = PillowDrawer(capture_frames=False, emit_images=True)
            world = World(width=2, height=2, drawer=drawer, logger=False)
            robot = Robot(position=(0, 0), direction='R')
            world.add_piece(robot)
            robot.move()
        finally:
            if previous_js is None:
                sys.modules.pop('js', None)
            else:
                sys.modules['js'] = previous_js
            if previous_pyodide is None:
                sys.modules.pop('pyodide', None)
            else:
                sys.modules['pyodide'] = previous_pyodide
            if previous_pyodide_ffi is None:
                sys.modules.pop('pyodide.ffi', None)
            else:
                sys.modules['pyodide.ffi'] = previous_pyodide_ffi

        self.assertTrue(messages)
        self.assertTrue(to_js_calls)
        self.assertEqual(messages[-1]['type'], 'img')
        self.assertIn('mime', messages[-1]['data'])
        self.assertIn('b64', messages[-1]['data'])

    def test_initial_draw_handles_marker_without_direction(self):
        drawer = PillowDrawer(capture_frames=False, emit_images=False)
        world = World(
            width=2,
            height=2,
            pieces={0: Beeper(position=(0, 0))},
            drawer=drawer,
            logger=False,
        )

        self.assertEqual(world.width, 2)
        self.assertIsNotNone(drawer.last_image)


if __name__ == '__main__':
    unittest.main()
