"""Load integration modules by file path, bypassing the HA-dependent package __init__.

The real `custom_components.tzm1026_manager.__init__` imports Home Assistant
at module level, which is unavailable offline. Tests load const/entities/
manager directly by file location under a synthetic package name, so relative
imports (`from .const import ...`) keep working without the real package init.
"""
import importlib.util
import sys
import types
from pathlib import Path

INTEGRATION_DIR = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "tzm1026_manager"
)
PKG_NAME = "tzm_under_test"


def _ensure_pkg():
    pkg = sys.modules.get(PKG_NAME)
    if pkg is None:
        pkg = types.ModuleType(PKG_NAME)
        pkg.__path__ = []
        sys.modules[PKG_NAME] = pkg
    return pkg


def load(modname):
    """Import <modname>.py from the integration dir; cached in sys.modules."""
    _ensure_pkg()
    full = f"{PKG_NAME}.{modname}"
    if full in sys.modules:
        return sys.modules[full]
    spec = importlib.util.spec_from_file_location(full, INTEGRATION_DIR / f"{modname}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[full] = mod
    spec.loader.exec_module(mod)
    return mod
