import json
import unittest
from pathlib import Path


class KaggleNotebookTests(unittest.TestCase):
    def test_kaggle_setup_notebook_is_valid_and_code_cells_compile(self):
        root = Path(__file__).resolve().parents[1]
        notebook_path = root / "kaggle" / "ace_step_setup.ipynb"
        notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
        self.assertEqual(notebook.get("nbformat"), 4)
        self.assertGreaterEqual(len(notebook.get("cells", [])), 6)
        code_cells = [cell for cell in notebook["cells"] if cell.get("cell_type") == "code"]
        self.assertGreaterEqual(len(code_cells), 4)
        for index, cell in enumerate(code_cells):
            source = cell.get("source", [])
            code = "".join(source) if isinstance(source, list) else source
            compile(code, f"{notebook_path}:cell-{index}", "exec")

    def test_notebook_does_not_enable_public_publishing(self):
        root = Path(__file__).resolve().parents[1]
        notebook = json.loads((root / "kaggle" / "ace_step_setup.ipynb").read_text(encoding="utf-8"))
        combined = "\n".join(
            "".join(cell.get("source", [])) if isinstance(cell.get("source", []), list) else cell.get("source", "")
            for cell in notebook["cells"]
        ).lower()
        self.assertNotIn("youtube.upload", combined)
        self.assertIn("does not publish to youtube", combined)


if __name__ == "__main__":
    unittest.main()
