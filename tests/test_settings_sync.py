"""Static sync checks between settings writers (Wave 4 A2/A3).

Parses websocket.py / config_flow.py / const.py with stdlib ast (no HA
imports needed) and asserts the allowlist, the voluptuous schema and the
OptionsFlow fields cover exactly the same keys, and that both title paths
share the collapsing behavior.
Run from the repository root:  python -B -m unittest discover -s tests -t .
"""
import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _pkgloader import INTEGRATION_DIR, load  # noqa: E402

BASE = INTEGRATION_DIR


def _const_names(tree, func_name):
    """CONF_* names referenced inside a function (Name/Attribute nodes)."""
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == func_name:
            for sub in ast.walk(node):
                if isinstance(sub, ast.Name) and sub.id.startswith("CONF_"):
                    out.add(sub.id)
    return out


class SettingsSyncTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.const = load("const")
        cls.ws_tree = ast.parse((BASE / "websocket.py").read_text(encoding="utf-8"))
        cls.cf_tree = ast.parse((BASE / "config_flow.py").read_text(encoding="utf-8"))

    def _ws_schema_keys(self):
        for node in ast.walk(self.ws_tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "ws_set_settings":
                for dec in node.decorator_list:
                    if isinstance(dec, ast.Call) and getattr(dec.func, "attr", "") == "websocket_command":
                        schema = dec.args[0]
                        if isinstance(schema, ast.Dict):
                            keys = []
                            for k in schema.keys:
                                if isinstance(k, ast.Call) and getattr(k.func, "attr", "") == "Optional":
                                    a = k.args[0]
                                    keys.append(a.attr if isinstance(a, ast.Attribute) else a.id)
                            return set(keys)
        raise AssertionError("ws_set_settings schema not found")

    def _options_flow_keys(self):
        for node in ast.walk(self.cf_tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "async_step_init":
                for sub in ast.walk(node):
                    if (
                        isinstance(sub, ast.Call)
                        and isinstance(sub.func, ast.Attribute)
                        and sub.func.attr == "Schema"
                        and sub.args
                        and isinstance(sub.args[0], ast.Dict)
                    ):
                        keys = []
                        for k in sub.args[0].keys:
                            if isinstance(k, ast.Call) and getattr(k.func, "attr", "") == "Required":
                                a = k.args[0]
                                keys.append(a.attr if isinstance(a, ast.Attribute) else a.id)
                        return set(keys)
        raise AssertionError("OptionsFlow schema not found")

    def test_allowlist_matches_ws_schema(self):
        schema_keys = self._ws_schema_keys()
        allowlist_values = set(self.const.SETTINGS_KEYS)
        # map CONF_* constant names to their string values via const module
        by_name = {n: getattr(self.const, n) for n in schema_keys}
        self.assertEqual(set(by_name.values()), allowlist_values)

    def test_allowlist_matches_options_flow(self):
        flow_keys = self._options_flow_keys()
        by_name = {n: getattr(self.const, n) for n in flow_keys}
        self.assertEqual(set(by_name.values()), set(self.const.SETTINGS_KEYS))

    def test_both_title_paths_collapse(self):
        ws_src = (BASE / "websocket.py").read_text(encoding="utf-8")
        cf_src = (BASE / "config_flow.py").read_text(encoding="utf-8")
        self.assertIn("collapse_spaces", ws_src)
        self.assertIn("normalize_sidebar_title", cf_src)
        # options flow must not accept-then-store an overlong title
        self.assertIn("normalize_sidebar_title", cf_src)

    def test_unknown_keys_rejected_before_write(self):
        ws_src = (BASE / "websocket.py").read_text(encoding="utf-8")
        handler = ws_src.split("async def ws_set_settings")[1]
        unknown_pos = handler.find("unknown = sorted")
        update_pos = handler.find("async_update_entry")
        self.assertNotEqual(unknown_pos, -1)
        self.assertLess(unknown_pos, update_pos)

    def test_no_new_settings_keys_without_sync(self):
        # Every CONF_* key defined in const must be covered by SETTINGS_KEYS,
        # otherwise a writer could silently drop a setting.
        import re

        const_src = (BASE / "const.py").read_text(encoding="utf-8")
        defined = set(re.findall(r"^(CONF_\w+)\s*=", const_src, re.M))
        values = {getattr(self.const, n) for n in defined}
        self.assertEqual(values, set(self.const.SETTINGS_KEYS))


if __name__ == "__main__":
    unittest.main()
