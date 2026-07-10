# Hook scripts use hyphens (build-source-map.py) — not directly importable.
# Pre-load them under underscore aliases so tests can do:
#   from build_source_map import build_source_map
import importlib.util
import sys
from pathlib import Path

HOOKS_DIR = Path(__file__).parent.parent


def pytest_configure(config):
    for path in sorted(HOOKS_DIR.glob("*.py")):
        module_name = path.stem.replace("-", "_")
        if module_name in sys.modules:
            continue
        spec = importlib.util.spec_from_file_location(module_name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
