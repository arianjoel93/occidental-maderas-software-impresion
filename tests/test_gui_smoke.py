import inspect
import unittest

from occidental.flet_app import LabelApp, main


class GuiSmokeTest(unittest.TestCase):
    def test_application_entrypoint_and_navigation_are_importable(self):
        self.assertTrue(inspect.iscoroutinefunction(main))
        self.assertIn('Historial', inspect.getsource(LabelApp.navigate))
