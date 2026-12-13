"""Comparaciones deterministas de composición y consentimiento."""
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from utils.edition import plan_card,select_family


class SelectionTests(TestCase):
    def test_rotation(self):
        rights=dict(license="original",evidence="qa",origin="qa",scope=["ig"],credit="qa",
                    status="verified",expires="2099-12-01T00:00:00Z")
        item=dict(import_id="a",revision=1,titulo="Una feria de ejemplo",seccion="cultura",
                  edition=dict(deck="Ejemplo",orientation="portrait",rights=rights,label="Arte",source="qa",factId="a"))
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"cards.json"
            one=plan_card(item,True,path)
            self.assertEqual(one["templateId"],"v3/cultura")
            self.assertEqual(plan_card(dict(item,import_id="b"),True,path)["templateId"],"v3/registro")
            self.assertEqual(plan_card(item,True,path),one)
            rights["status"]="unknown"
            with self.assertRaises(ValueError):
                plan_card(item,True,path)
            self.assertEqual(select_family(dict(item,judicial=True),True),"registro")
