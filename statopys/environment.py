"""Відомості про середовище виконання, потрібні для відтворюваності результатів."""

import platform
import sys
from importlib.metadata import version

PACKAGES = ("statopys", "numpy", "pandas", "scipy", "statsmodels", "plotly", "openpyxl")


def versions() -> dict[str, str]:
    """Повертає версії Python і бібліотек, від яких залежать числові результати."""
    result = {"python": platform.python_version()}
    if sys.platform == "emscripten":
        import pyodide

        result["pyodide"] = pyodide.__version__
    return result | {name: version(name) for name in PACKAGES}
