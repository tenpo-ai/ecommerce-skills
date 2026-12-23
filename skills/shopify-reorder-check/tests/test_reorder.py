"""Run from the skill folder: python3 -m unittest discover -s tests -v"""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "scripts")
sys.path.insert(0, SCRIPTS)
import reorder  # noqa: E402

OPTS = dict(late_days=0.0, sales_days=30.0, buffer_days=3.0, order_days=45.0, soon_days=7.0)


def item(**kw):
    base = dict(id="X", on_hand=0.0, units_sold=0.0)
    base.update(kw)
    return base


def run(args, content=None, raw=None, suffix=".csv"):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "in" + suffix)
        with open(path, "wb") as f:
            f.write(raw if raw is not None else content.encode("utf-8"))
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "reorder.py"), path] + args,
                           capture_output=True, text=True, cwd=d)
        return p


def run_json(content=None, raw=None, args=()):
    p = run(["--json", *args], content=content, raw=raw)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)


class Maths(unittest.TestCase):
    def test_hand_checked_order_now(self):
        # 180 sold / 30 days = 6/day. Reorder point 6 x (10 + 3) = 78.
        # Order-up-to 6 x (10 + 3 + 45) = 348, minus 64 in stock = 284.
        r = reorder.analyse(item(on_hand=64, units_sold=180, lead_days=10), OPTS)
        self.assertEqual(r["status"], "ORDER NOW")
        self.assertAlmostEqual(r["daily"], 6.0)
        self.assertEqual(r["reorder_point"], 78)
        self.assertAlmostEqual(r["cover_days"], 64 / 6)
        self.assertEqual(r["order_qty"], 284)
        # Arrival check: after 10 days, 64 - 60 + 284 = 288 = 48 days = buffer + order days.
        self.assertAlmostEqual((64 - 60 + r["order_qty"]) / 6, 48.0)

    def test_on_order_counts_toward_position_not_shelf_cover(self):
        r = reorder.analyse(item(on_hand=58, on_order=100, units_sold=45, lead_days=12), OPTS)
        self.assertAlmostEqual(r["cover_days"], 58 / 1.5)
        self.assertAlmostEqual(r["cover_with_inbound"], 158 / 1.5)
        self.assertEqual(r["status"], "OK")
        self.assertAlmostEqual(r["days_to_reorder"], (158 - 22.5) / 1.5)

    def test_soon_window(self):
        # 3/day, lead 10 + buffer 3 -> ROP 39. Stock 54 -> 5 days until ROP -> SOON.
        r = reorder.analyse(item(on_hand=54, units_sold=90, lead_days=10), OPTS)
        self.assertEqual(r["status"], "SOON")
        self.assertAlmostEqual(r["days_to_reorder"], 5.0)
        self.assertEqual(r["order_qty"], 3 * 58 - 54)
        r = reorder.analyse(item(on_hand=70, units_sold=90, lead_days=10), OPTS)
        self.assertEqual(r["status"], "OK")
        self.assertEqual(r["order_qty"], 0)

    def test_exactly_at_reorder_point_is_order_now(self):
        r = reorder.analyse(item(on_hand=39, units_sold=90, lead_days=10), OPTS)
        self.assertEqual(r["status"], "ORDER NOW")

    def test_reorder_point_and_qty_round_up(self):
        # 10 sold / 30 = 0.333/day; ROP 0.333 x 13 = 4.33 -> 5; target 0.333 x 58 = 19.33 -> 20 - 2 = 18
        r = reorder.analyse(item(on_hand=2, units_sold=10, lead_days=10), OPTS)
        self.assertEqual(r["reorder_point"], 5)
        self.assertEqual(r["order_qty"], 18)

    def test_late_delivery_counts_only_the_extra_shortfall(self):
        # 3/day, lead 14, stock 35. On time short 42-35 = 7. 7 days late: 63-35 = 28. Extra 21 x 8 = 168.
        opts = dict(OPTS, late_days=7)
        r = reorder.analyse(item(on_hand=35, units_sold=90, lead_days=14, unit_margin=8), opts)
        self.assertAlmostEqual(r["short_on_time"], 7)
        self.assertAlmostEqual(r["short_late"], 28)
        self.assertAlmostEqual(r["profit_at_risk_late"], 168)

    def test_negative_stock(self):
        # Shopify lets available go below zero when overselling.
        r = reorder.analyse(item(on_hand=-4, units_sold=24, lead_days=10, unit_margin=5),
                            dict(OPTS, late_days=5))
        self.assertEqual(r["status"], "ORDER NOW")
        self.assertEqual(r["cover_days"], 0)
        # Order covers the 4 owed units too: 0.8 x 58 = 46.4 - (-4) = 50.4 -> 51
        self.assertEqual(r["order_qty"], 51)
        # Owed units are not counted as lost sales: 0.8 x 10 = 8 on time, 0.8 x 15 = 12 late.
        self.assertAlmostEqual(r["short_on_time"], 8)
        self.assertAlmostEqual(r["short_late"], 12)
        self.assertTrue(any("oversold" in n for n in r["notes"]))
        self.assertTrue(any("understated" in n for n in r["notes"]))

    def test_zero_stock_with_sales(self):
        r = reorder.analyse(item(on_hand=0, units_sold=30, lead_days=7), OPTS)
        self.assertEqual(r["status"], "ORDER NOW")
        self.assertEqual(r["cover_days"], 0)
        self.assertEqual(r["order_qty"], 55)

    def test_no_sales_never_divides_by_zero(self):
        r = reorder.analyse(item(on_hand=12, units_sold=0, lead_days=7), OPTS)
        self.assertEqual(r["status"], "NO SALES")
        self.assertIsNone(r["cover_days"])
        self.assertEqual(r["order_qty"], 0)
        r = reorder.analyse(item(on_hand=0, units_sold=0), OPTS)
        self.assertIn("demand unknown", r["notes"][0])

    def test_missing_lead_time_is_not_guessed(self):
        r = reorder.analyse(item(on_hand=10, units_sold=30), OPTS)
        self.assertEqual(r["status"], "NEED LEAD TIME")
        self.assertIsNone(r["reorder_point"])
        self.assertEqual(r["order_qty"], 0)
        self.assertAlmostEqual(r["cover_days"], 10)

    def test_zero_lead_and_zero_buffer_allowed(self):
        r = reorder.analyse(item(on_hand=1, units_sold=30, lead_days=0, buffer_days=0), OPTS)
        self.assertEqual(r["reorder_point"], 0)
        self.assertEqual(r["status"], "SOON")

    def test_negative_net_sales_clamped(self):
        r = reorder.analyse(item(on_hand=5, units_sold=-2, lead_days=5), OPTS)
        self.assertEqual(r["status"], "NO SALES")
        self.assertTrue(any("returns" in n for n in r["notes"]))

    def test_low_confidence_flag(self):
        r = reorder.analyse(item(on_hand=12, units_sold=3, lead_days=30), OPTS)
        self.assertTrue(any(n.startswith("low confidence") for n in r["notes"]))

    def test_custom_sales_window(self):
        r = reorder.analyse(item(on_hand=50, units_sold=56, sales_days=28, lead_days=5), OPTS)
        self.assertAlmostEqual(r["daily"], 2.0)

    def test_ranking(self):
        rows = [reorder.analyse(item(id=i, **kw), OPTS) for i, kw in [
            ("ok", dict(on_hand=500, units_sold=30, lead_days=5)),
            ("dead", dict(on_hand=9, units_sold=0, lead_days=5)),
            ("urgent2", dict(on_hand=5, units_sold=30, lead_days=10)),
            ("urgent1", dict(on_hand=1, units_sold=30, lead_days=10)),
            ("nolead", dict(on_hand=1, units_sold=30)),
        ]]
        self.assertEqual([r["id"] for r in reorder.rank(rows)],
                         ["urgent1", "urgent2", "nolead", "ok", "dead"])


class Numbers(unittest.TestCase):
    def test_parse(self):
        p = reorder.parse_number
        cases = {"1,234": 1234, "$12.50": 12.5, "£1,234.50": 1234.5, " 7 ": 7, "(5)": -5,
                 "-3": -3, "−3": -3, "12 units": 12, "1 234": 1234, "1'234": 1234,
                 "1.234,50": 1234.5, "€ 9,99": 9.99, "0": 0}
        for raw, want in cases.items():
            self.assertAlmostEqual(p(raw), want, msg=raw)
        self.assertIsNone(p(""))
        self.assertIsNone(p("N/A"))
        self.assertAlmostEqual(p("1,5", decimal_comma=True), 1.5)
        self.assertAlmostEqual(p("1.234", decimal_comma=True), 1234)
        for bad in ("abc", "40%", "1-2", "--"):
            with self.assertRaises(ValueError, msg=bad):
                p(bad)


class MessyFiles(unittest.TestCase):
    HEADER = "sku,on_hand,units_sold,lead_days\n"

    def test_original_column_names_still_work(self):
        out = run_json("sku,on_hand,sold_last_30,lead_days,unit_margin\nA,64,180,10,20\n")
        self.assertEqual(out["items"][0]["order_qty"], 284)

    def test_bom_crlf_header_whitespace_case_and_blank_rows(self):
        raw = ("﻿  SKU , On Hand ,Units Sold,Lead Days\r\n\r\nA,64,180,10\r\n,,,\r\n"
               "B,1,0,5\r\n").encode("utf-8")
        out = run_json(raw=raw)
        self.assertEqual([i["id"] for i in out["items"]], ["A", "B"])

    def test_semicolon_and_decimal_comma(self):
        out = run_json("sku;on_hand;units_sold;lead_days;unit_margin\n"
                       "A;1.200;900;10;12,50\n")
        it = out["items"][0]
        self.assertEqual(it["on_hand"], 1200)
        self.assertEqual(it["margin"], 12.5)

    def test_tab_delimited_utf16(self):
        raw = "sku\ton_hand\tunits_sold\tlead_days\nA\t10\t30\t5\n".encode("utf-16")
        self.assertEqual(run_json(raw=raw)["items"][0]["id"], "A")

    def test_cp1252_file(self):
        raw = "sku,name,on_hand,units_sold,lead_days\nA,Caf\xe9 mug,10,30,5\n".encode("cp1252")
        self.assertEqual(run_json(raw=raw)["items"][0]["name"], "Café mug")

    def test_thousands_and_currency(self):
        out = run_json('sku,on_hand,units_sold,lead_days,unit_margin\nA,"1,500","3,000",10,$4.25\n')
        self.assertEqual(out["items"][0]["on_hand"], 1500)
        self.assertEqual(out["items"][0]["margin"], 4.25)

    def test_shopify_style_headers(self):
        out = run_json("Variant SKU,On hand (current),Available (not editable),"
                       "Incoming (not editable),Net quantity,Lead time\n"
                       "A,15,10,5,30,7\n")
        it = out["items"][0]
        self.assertEqual(it["on_hand"], 10)        # Available preferred over On hand
        self.assertEqual(it["on_order"], 5)

    def test_bad_row_is_skipped_and_reported_not_fatal(self):
        out = run_json(self.HEADER + "A,ten,30,5\nB,10,30,5\nC,,30,5\nD,5,30,-1\n")
        self.assertEqual([i["id"] for i in out["items"]], ["B"])
        reasons = {s["id"]: s["reason"] for s in out["skipped"]}
        self.assertIn("not a number", reasons["A"])
        self.assertIn("blank", reasons["C"])
        self.assertIn("negative", reasons["D"])

    def test_percentage_margin_rejected(self):
        out = run_json("sku,on_hand,units_sold,lead_days,unit_margin\nA,5,30,5,40%\n"
                       "B,5,30,5,4\n")
        self.assertIn("percentage", out["skipped"][0]["reason"])

    def test_variants_without_sku_use_name(self):
        out = run_json("sku,name,on_hand,units_sold,lead_days\n,Shirt - S,5,30,5\n"
                       ",Shirt - M,5,30,5\n")
        self.assertEqual(sorted(i["id"] for i in out["items"]), ["Shirt - M", "Shirt - S"])

    def test_duplicate_sku_is_a_clear_error(self):
        p = run([], self.HEADER + "A,1,30,5\na,2,30,5\n")
        self.assertEqual(p.returncode, 2)
        self.assertIn("Duplicate item", p.stderr)
        self.assertIn("lines 2 and 3", p.stderr)

    def test_missing_columns_lists_what_was_found(self):
        p = run([], "Product,Stock\nA,5\n")
        self.assertEqual(p.returncode, 2)
        self.assertIn("units_sold", p.stderr)
        self.assertIn("Columns found: Product, Stock", p.stderr)
        self.assertNotIn("Traceback", p.stderr)

    def test_empty_and_header_only_files(self):
        self.assertEqual(run([], "").returncode, 2)
        p = run([], self.HEADER)
        self.assertEqual(p.returncode, 2)
        self.assertIn("No usable rows", p.stderr)

    def test_missing_file(self):
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "reorder.py"), "/nope.csv"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertIn("Cannot open", p.stderr)

    def test_no_lead_time_column(self):
        p = run([], "sku,on_hand,units_sold\nA,10,30\n")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("NEED LEAD TIME", p.stdout)
        self.assertIn("no lead_days column", p.stderr)

    def test_large_file_and_limit(self):
        rows = "".join(f"S{i},{i % 50},{i % 37},{i % 20}\n" for i in range(20000))
        p = run([], self.HEADER + rows)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("more rows not shown", p.stdout)
        self.assertLess(len(p.stdout.splitlines()), 60)


class Outputs(unittest.TestCase):
    def test_sample_text_summary_and_out_csv(self):
        sample = os.path.join(HERE, "..", "examples", "sample-inventory.csv")
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "ranked.csv")
            p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "reorder.py"), sample,
                                "--late-days", "7", "--out", out],
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("LS-M about 284 units", p.stdout)
            self.assertIn("about 59 more units", p.stdout)
            self.assertIn("928.00", p.stdout)
            self.assertIn("Nothing has been ordered", p.stdout)
            with open(out, encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(rows[0]["id"], "LS-M")
            self.assertEqual(rows[0]["order_qty"], "284")
            self.assertEqual(len(rows), 7)

    def test_json_is_valid_and_has_no_infinity(self):
        p = run(["--json"], "sku,on_hand,units_sold,lead_days\nA,5,0,5\n")
        self.assertNotIn("Infinity", p.stdout)
        self.assertEqual(json.loads(p.stdout)["items"][0]["status"], "NO SALES")

    def test_bad_flags(self):
        self.assertEqual(run(["--sales-days", "0"], "sku,on_hand,units_sold\nA,1,1\n").returncode, 2)
        self.assertEqual(run(["--late-days", "-1"], "sku,on_hand,units_sold\nA,1,1\n").returncode, 2)


if __name__ == "__main__":
    unittest.main()
