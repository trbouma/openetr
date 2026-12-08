"""Guard the current OpenETR vocabulary without renaming wire fields."""
from pathlib import Path
import unittest

from app.main import templates

TEMPLATES = Path(__file__).parents[1] / 'app' / 'templates'


class InterfaceTerminologyTests(unittest.TestCase):
    def test_templates_compile_and_omit_legacy_labels(self):
        for path in TEMPLATES.glob('*.html'):
            with self.subTest(template=path.name):
                templates.env.get_template(path.name)
                text = path.read_text()
                for legacy in ('Digital Controllable Record', 'DCR', 'Control Graph',
                               'Anchor Record', 'a Evidence Graph'):
                    self.assertNotIn(legacy, text)

    def test_recognition_and_identity_are_separate(self):
        text = templates.env.get_template('_evaluation_boundary.html').render()
        self.assertIn('not proof of ownership', text)
        self.assertIn('Key-Based Identifier', text)
        for name in ('query_etr_result.html', 'warehouse_receipt_result.html', 'public_etr_check.html'):
            self.assertIn("include '_evaluation_boundary.html'", (TEMPLATES / name).read_text())

    def test_current_model_and_readback_labels(self):
        overview = (TEMPLATES / 'overview.html').read_text()
        for term in ('Digital Artifact', 'Evidence Graph', 'Consequential State', 'Digital Original'):
            self.assertIn(term, overview)
        warehouse = (TEMPLATES / 'warehouse_receipt_result.html').read_text()
        self.assertIn('Relay readback', warehouse)
        self.assertIn('control_result.verification.exact', warehouse)
