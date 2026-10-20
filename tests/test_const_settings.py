"""Regression tests for sidebar-title normalization and settings allowlist.

Covers Wave 4 A2/A3. Pure stdlib, no Home Assistant dependency:
`const.py` has no third-party imports.
Run from the repository root:  python -B -m unittest discover -s tests -t .
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _pkgloader import load  # noqa: E402

const = load("const")

CONF_DEVICE_ID = const.CONF_DEVICE_ID
CONF_MAX_RECORDS = const.CONF_MAX_RECORDS
CONF_REQUIRE_ADMIN = const.CONF_REQUIRE_ADMIN
CONF_RETENTION_DAYS = const.CONF_RETENTION_DAYS
CONF_SHOW_IN_SIDEBAR = const.CONF_SHOW_IN_SIDEBAR
CONF_SIDEBAR_TITLE = const.CONF_SIDEBAR_TITLE
DEFAULT_SIDEBAR_TITLE = const.DEFAULT_SIDEBAR_TITLE
SETTINGS_KEYS = const.SETTINGS_KEYS
SIDEBAR_TITLE_MAX_LEN = const.SIDEBAR_TITLE_MAX_LEN
collapse_spaces = const.collapse_spaces
normalize_sidebar_title = const.normalize_sidebar_title


class CollapseSpacesTest(unittest.TestCase):
    def test_trims_and_collapses(self):
        self.assertEqual(collapse_spaces("  V\u00e2n   Tay  "), "V\u00e2n Tay")
        self.assertEqual(collapse_spaces("\tA\nB  C "), "A B C")

    def test_non_string_coerced(self):
        self.assertEqual(collapse_spaces(123), "123")
        self.assertEqual(collapse_spaces(None), "None")

    def test_empty(self):
        self.assertEqual(collapse_spaces(""), "")
        self.assertEqual(collapse_spaces("   "), "")


class NormalizeSidebarTitleTest(unittest.TestCase):
    def test_valid_unchanged(self):
        self.assertEqual(normalize_sidebar_title("V\u00e2n Tay"), "V\u00e2n Tay")

    def test_whitespace_normalized(self):
        self.assertEqual(normalize_sidebar_title("  V\u00e2n   Tay  "), "V\u00e2n Tay")

    def test_empty_falls_back_to_default(self):
        self.assertEqual(normalize_sidebar_title(""), DEFAULT_SIDEBAR_TITLE)
        self.assertEqual(normalize_sidebar_title("   \t\n "), DEFAULT_SIDEBAR_TITLE)

    def test_overlong_capped_at_30(self):
        long_title = "x" * 31
        out = normalize_sidebar_title(long_title)
        self.assertEqual(len(out), SIDEBAR_TITLE_MAX_LEN)
        self.assertEqual(out, "x" * 30)
        self.assertEqual(normalize_sidebar_title("y" * 30), "y" * 30)

    def test_default_is_valid_vietnamese(self):
        self.assertEqual(DEFAULT_SIDEBAR_TITLE, "V\u00e2n Tay")
        self.assertTrue(1 <= len(DEFAULT_SIDEBAR_TITLE) <= SIDEBAR_TITLE_MAX_LEN)

    def test_unicode_preserved(self):
        self.assertEqual(normalize_sidebar_title("  C\u1eeda s\u1ed5  "), "C\u1eeda s\u1ed5")


class SettingsKeysTest(unittest.TestCase):
    def test_exactly_six_keys(self):
        self.assertEqual(
            tuple(SETTINGS_KEYS),
            (
                CONF_SHOW_IN_SIDEBAR,
                CONF_SIDEBAR_TITLE,
                CONF_REQUIRE_ADMIN,
                CONF_RETENTION_DAYS,
                CONF_MAX_RECORDS,
                CONF_DEVICE_ID,
            ),
        )

    def test_string_values(self):
        self.assertEqual(
            set(SETTINGS_KEYS),
            {
                "show_in_sidebar",
                "sidebar_title",
                "require_admin",
                "retention_days",
                "max_records",
                "device_id",
            },
        )


if __name__ == "__main__":
    unittest.main()
