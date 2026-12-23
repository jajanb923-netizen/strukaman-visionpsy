import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from strukaman import validate, extract_json, parse_idr

OK = {"shop": "Warung Berkah", "unreadable": False, "printed_total": 25000,
      "items": [{"name": "Nasi", "qty": 2, "price": 10000},
                {"name": "Teh", "qty": 1, "price": 5000}]}

class T(unittest.TestCase):
    def test_accept_exact(self):
        r = validate(OK, blur=4000); self.assertEqual(r["verdict"], "ACCEPT")
        self.assertEqual(r["difference"], 0)
    def test_mismatch_human_confirm(self):
        d = dict(OK, printed_total=26000); r = validate(d, blur=4000)
        self.assertEqual((r["verdict"], r["difference"]), ("HUMAN_CONFIRM", 1000))
    def test_missing_total_never_invented(self):
        r = validate(dict(OK, printed_total=None), blur=4000)
        self.assertEqual(r["verdict"], "HUMAN_CONFIRM"); self.assertIsNone(r["printed_total"])
    def test_blurry_retake(self):
        self.assertEqual(validate(OK, blur=976)["verdict"], "NEED_RETAKE")
    def test_garbage_retake(self):
        self.assertEqual(validate(None)["verdict"], "NEED_RETAKE")
        self.assertIsNone(extract_json("no json here"))
    def test_parse_idr(self):
        self.assertEqual(parse_idr("Rp25.000"), 25000); self.assertIsNone(parse_idr(None))

if __name__ == "__main__":
    unittest.main()
