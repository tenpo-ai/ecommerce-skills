"""Fixtures use the column names from Shopify's help pages (inventory CSV and reports)."""
import csv
import io
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "scripts", "shopify_to_input.py")

ALL_STATES = (
    "Handle,Title,Option1 Name,Option1 Value,Option2 Name,Option2 Value,Option3 Name,"
    "Option3 Value,SKU,HS Code,COO,Location,Bin name,Incoming (not editable),"
    "Unavailable (not editable),Committed (not editable),Available (not editable),"
    "On hand (current),On hand (new)\n"
    "linen-shirt,Linen shirt,Size,M,,,,,LS-M,,,Shop,,0,0,2,40,42,\n"
    "linen-shirt,Linen shirt,Size,M,,,,,LS-M,,,Warehouse,,20,0,0,24,24,\n"
    "linen-shirt,Linen shirt,Size,L,,,,,LS-L,,,Shop,,0,0,0,-3,-3,\n"
    "tote,Canvas tote,Title,Default Title,,,,,,,,Shop,,0,0,0,35,35,\n"
    "mug,Ceramic mug,Title,Default Title,,,,,MUG,,,Shop,,0,0,0,\"1,200\",\"1,200\",\n"
)
AVAILABLE_FMT = (
    "Handle,Title,Option1 Name,Option1 Value,Option2 Name,Option2 Value,Option3 Name,"
    "Option3 Value,SKU,HS Code,COO,Shop,Warehouse\n"
    "linen-shirt,Linen shirt,Size,M,,,,,LS-M,,,40,24\n"
    "tote,Canvas tote,Title,Default Title,,,,,,,,35,0\n"
)
SALES = (
    "Product title,Variant title,Variant SKU,Net quantity,Gross sales\n"
    "Linen shirt,M,LS-M,100,\"$2,000.00\"\n"
    "Linen shirt,M,LS-M,80,\"$1,600.00\"\n"      # same variant on two rows (e.g. two channels)
    "Linen shirt,L,LS-L,24,$480.00\n"
    "Canvas tote,Default Title,,90,$900.00\n"    # no SKU: matched by title
)
LEADS = "sku,lead_days,unit_margin\nLS-M,10,20\nLS-L,10,20\nGHOST,5,1\n"


def run(files, args):
    with tempfile.TemporaryDirectory() as d:
        paths = {}
        for name, content in files.items():
            paths[name] = os.path.join(d, name + ".csv")
            with open(paths[name], "w", encoding="utf-8", newline="") as f:
                f.write(content)
        argv = [a.format(**paths) for a in args]
        p = subprocess.run([sys.executable, SCRIPT] + argv, capture_output=True, text=True)
        rows = list(csv.DictReader(io.StringIO(p.stdout))) if p.returncode == 0 else None
        return p, rows


class Build(unittest.TestCase):
    def test_all_states_sums_locations_and_joins(self):
        p, rows = run({"inv": ALL_STATES, "sales": SALES, "leads": LEADS},
                      ["--inventory", "{inv}", "--sales", "{sales}", "--sales-days", "30",
                       "--lead-times", "{leads}"])
        self.assertEqual(p.returncode, 0, p.stderr)
        by = {(r["sku"] or r["name"]): r for r in rows}
        self.assertEqual(by["LS-M"]["on_hand"], "64")       # 40 + 24 available
        self.assertEqual(by["LS-M"]["on_order"], "20")
        self.assertEqual(by["LS-M"]["units_sold"], "180")   # 100 + 80
        self.assertEqual(by["LS-M"]["lead_days"], "10")
        self.assertEqual(by["LS-M"]["unit_margin"], "20")
        self.assertEqual(by["LS-L"]["on_hand"], "-3")       # negative available kept
        self.assertEqual(by["Canvas tote"]["units_sold"], "90")
        self.assertEqual(by["Canvas tote"]["lead_days"], "")  # never guessed
        self.assertEqual(by["MUG"]["on_hand"], "1200")
        self.assertEqual(by["MUG"]["units_sold"], "0")
        self.assertIn("GHOST", p.stderr)                     # unmatched lead row reported
        self.assertIn("Items without a lead time: 2", p.stderr)

    def test_location_filter(self):
        p, rows = run({"inv": ALL_STATES, "sales": SALES},
                      ["--inventory", "{inv}", "--sales", "{sales}", "--sales-days", "30",
                       "--location", "shop"])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual({r["sku"]: r["on_hand"] for r in rows}["LS-M"], "40")

    def test_unknown_location_is_an_error(self):
        p, _ = run({"inv": ALL_STATES, "sales": SALES},
                   ["--inventory", "{inv}", "--sales", "{sales}", "--sales-days", "30",
                    "--location", "Mars"])
        self.assertEqual(p.returncode, 2)
        self.assertIn("Locations in file", p.stderr)

    def test_available_format_sums_location_columns(self):
        p, rows = run({"inv": AVAILABLE_FMT, "sales": SALES},
                      ["--inventory", "{inv}", "--sales", "{sales}", "--sales-days", "30",
                       "--lead-days", "14"])
        self.assertEqual(p.returncode, 0, p.stderr)
        by = {(r["sku"] or r["name"]): r for r in rows}
        self.assertEqual(by["LS-M"]["on_hand"], "64")
        self.assertEqual(by["LS-M"]["lead_days"], "14")
        self.assertIn("summed columns: Shop, Warehouse", p.stderr)

    def test_mismatched_sales_file_is_refused(self):
        sales = "Product title,Variant SKU,Net quantity\nOther,Z1,5\nOther2,Z2,5\nOther3,Z3,4\n"
        p, _ = run({"inv": AVAILABLE_FMT, "sales": sales},
                   ["--inventory", "{inv}", "--sales", "{sales}", "--sales-days", "30"])
        self.assertEqual(p.returncode, 2)
        self.assertIn("did not match", p.stderr)

    def test_sales_without_quantity_column(self):
        p, _ = run({"inv": AVAILABLE_FMT, "sales": "Product title,Net sales\nA,10\n"},
                   ["--inventory", "{inv}", "--sales", "{sales}", "--sales-days", "30"])
        self.assertEqual(p.returncode, 2)
        self.assertIn("Columns found: Product title, Net sales", p.stderr)

    def test_output_feeds_reorder(self):
        with tempfile.TemporaryDirectory() as d:
            inv, sales, out = (os.path.join(d, n) for n in ("i.csv", "s.csv", "o.csv"))
            for path, text in ((inv, ALL_STATES), (sales, SALES)):
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
            subprocess.run([sys.executable, SCRIPT, "--inventory", inv, "--sales", sales,
                            "--sales-days", "30", "--lead-days", "10", "-o", out],
                           check=True, capture_output=True)
            p = subprocess.run([sys.executable, os.path.join(HERE, "..", "scripts", "reorder.py"),
                                out], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("ORDER NOW", p.stdout)


if __name__ == "__main__":
    unittest.main()
