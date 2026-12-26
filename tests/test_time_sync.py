import sys
from datetime import datetime
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from main import DEFAULT_SELECTOR, OBSERVER_SCRIPT_TEMPLATE, validate_url
from time_sync import IST, format_countdown, format_ist_ms, parse_ist_target, estimate_clock_offset_seconds


class TestTimeSync(unittest.TestCase):
    def test_parse_hms_today(self):
        now = datetime(2026, 12, 25, 17, 0, 0, tzinfo=IST)
        target = parse_ist_target("20:00:00", now_ist=now)
        self.assertEqual(target, datetime(2026, 12, 25, 20, 0, 0, tzinfo=IST))

    def test_parse_hm_today(self):
        now = datetime(2026, 12, 25, 17, 0, 0, tzinfo=IST)
        target = parse_ist_target("20:15", now_ist=now)
        self.assertEqual(target, datetime(2026, 12, 25, 20, 15, 0, tzinfo=IST))

    def test_parse_full_datetime(self):
        target = parse_ist_target("2026-12-31 23:59:59")
        self.assertEqual(target, datetime(2026, 12, 31, 23, 59, 59, tzinfo=IST))

    def test_parse_invalid_raises(self):
        with self.assertRaises(ValueError):
            parse_ist_target("not-a-time")
        with self.assertRaises(ValueError):
            parse_ist_target("")

    def test_format_ist_ms(self):
        dt = datetime(2026, 12, 25, 20, 0, 5, 123456, tzinfo=IST)
        self.assertEqual(format_ist_ms(dt), "20:00:05.123 IST")

    def test_format_countdown(self):
        self.assertEqual(format_countdown(3661), "1:01:01")
        self.assertEqual(format_countdown(-5), "0:00:00")

    def test_offline_offset_fallback(self):
        offset, source = estimate_clock_offset_seconds(urls=("http://127.0.0.1:1/",), timeout=0.2)
        self.assertEqual(offset, 0.0)
        self.assertIsNone(source)

    def test_validate_url(self):
        self.assertEqual(validate_url("https://www.district.in/events/test"), "https://www.district.in/events/test")
        with self.assertRaises(ValueError):
            validate_url("district.in/no-scheme")

    def test_observer_script_contains_key_hooks(self):
        self.assertIn("MutationObserver", OBSERVER_SCRIPT_TEMPLATE)
        self.assertIn("aria-disabled", OBSERVER_SCRIPT_TEMPLATE)
        self.assertEqual(DEFAULT_SELECTOR, 'button[aria-label="Book tickets"]')


if __name__ == "__main__":
    unittest.main()
