import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETUP = """
import builtins
from services import data_service as ds, category_service as cat, supplier_service as sup
from services import product_service as prod, purchase_service as pur, sales_service as sal
ds.load()
def run(action, *answers):
    values = [str(a) for a in answers]
    builtins.input = lambda prompt="": values.pop(0)
    action()
run(cat.add, "Cat", "")
run(sup.add, "One", "A", "0300-1234567", "a@b.com", "x")
run(sup.add, "Two", "B", "0300-7654321", "b@b.com", "y")
run(prod.add, "Item", 1, 1, 10, 20, 1, 5)
"""

class AppTests(unittest.TestCase):
    def check(self, code):
        with tempfile.TemporaryDirectory() as temp:
            app = Path(temp) / "app"
            shutil.copytree(ROOT, app, ignore=shutil.ignore_patterns(".git", "screenshots", "data"))
            result = subprocess.run([sys.executable, "-c", SETUP + code], cwd=app, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_oversell_is_blocked(self):
        self.check("""
run(sal.create, "C", 1, 99, 0)
assert ds.db["sales"] == [] and ds.db["products"][0]["quantity"] == 5""")

    def test_sale_reduces_stock(self):
        self.check("""
run(sal.create, "C", 1, 2, 0, "y")
assert ds.db["products"][0]["quantity"] == 3""")

    def test_wrong_supplier_is_blocked(self):
        self.check("""
run(pur.create, 2, 1, 0)
assert ds.db["purchases"] == []""")

    def test_failed_sale_is_rolled_back(self):
        self.check("""
def fail(*args): raise RuntimeError
sal.change_stock = fail
try:
    run(sal.create, "C", 1, 2, 0, "y")
except RuntimeError:
    pass
assert ds.db["sales"] == [] and ds.db["sale_items"] == []""")

    def test_used_category_is_not_deleted(self):
        self.check("""
run(cat.delete, 1)
assert len(ds.db["categories"]) == 1""")

if __name__ == "__main__":
    unittest.main()
