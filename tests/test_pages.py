"""Gerçek Streamlit ile: gizli anahtar yokken hiçbir sayfa çökmemeli, yönetici verisi açılmamalı."""
import os
import unittest
from importlib.util import find_spec

PAGES = ["dashboard", "matches", "league", "team", "players", "compare", "analysis", "report", "performance", "odds", "coupons", "history", "settings"]


@unittest.skipUnless(find_spec("streamlit"), "streamlit kurulu değil")
class PageTests(unittest.TestCase):
    def test_pages_without_secrets(self):
        from streamlit.testing.v1 import AppTest
        for page in PAGES:
            with self.subTest(page):
                app = AppTest.from_file(os.path.abspath("app.py"), default_timeout=60)
                app.run()
                app.switch_page(f"pages/{page}.py").run()
                self.assertEqual([e.value for e in app.exception], [])
                self.assertFalse(app.session_state["admin"])
