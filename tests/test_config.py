import unittest
from pathlib import Path
import yaml


class ProductionConfigTests(unittest.TestCase):
    def test_project_is_3d_only_and_not_approved_for_publishing(self):
        root = Path(__file__).resolve().parents[1]
        config = yaml.safe_load((root / "config.yaml").read_text(encoding="utf-8"))
        project = config["project"]
        self.assertEqual(project["style_rotation"], ["3d"])
        self.assertEqual(project["visual_style"], "3d-animated")
        self.assertFalse(project["publish_enabled"])
        self.assertFalse(project["production_approved"])
        self.assertFalse(project["analytics_enabled"])
        self.assertTrue(project["require_sung_vocals"])


if __name__ == "__main__":
    unittest.main()
