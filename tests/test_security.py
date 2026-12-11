import pathlib
import re
import unittest


class SecurityTests(unittest.TestCase):
    def test_no_secrets_in_repo(self):
        pattern = re.compile(r"sb_secret_[A-Za-z0-9_]{12,}|eyJ[A-Za-z0-9_-]{30,}|\d{8,10}:[A-Za-z0-9_-]{35}")
        for f in pathlib.Path(".").rglob("*"):
            if f.is_file() and f.suffix in {".py", ".toml", ".yml", ".md", ".sql", ".example"}:
                self.assertIsNone(pattern.search(f.read_text(errors="ignore")), str(f))
        self.assertIn(".streamlit/secrets.toml", pathlib.Path(".gitignore").read_text())

    def test_every_table_has_rls(self):
        sql = pathlib.Path("database/schema.sql").read_text()
        for table in re.findall(r"create table if not exists (\w+)", sql):
            self.assertIn(f"alter table {table} enable row level security", sql)


if __name__ == "__main__":
    unittest.main()
