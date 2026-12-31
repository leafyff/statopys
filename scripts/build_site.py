"""Складає статичний сайт для GitHub Pages у теці `_site`."""

import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app"
SITE = ROOT / "_site"


def read_pins() -> dict[str, str]:
    """Повертає зафіксовані версії пакетів із `constraints.txt`."""
    lines = (ROOT / "constraints.txt").read_text("utf-8").splitlines()
    return dict(line.split("==") for line in lines if "==" in line)


def browser_requirements() -> list[str]:
    """Повертає прямі залежності ядра з точними версіями."""
    project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))["project"]
    pins = read_pins()
    return [f"{name}=={pins[name]}" for name in project["dependencies"]]


def streamlit_config() -> dict[str, object]:
    """Переводить `.streamlit/config.toml` у плоский вигляд, якого очікує stlite."""
    config = tomllib.loads((ROOT / ".streamlit/config.toml").read_text("utf-8"))
    return {
        f"{section}.{key}": value
        for section, settings in config.items()
        for key, value in settings.items()
    }


def build_wheel(target: Path) -> str:
    """Збирає wheel ядра й повертає назву файлу."""
    subprocess.run(
        [sys.executable, "-m", "pip", "wheel", "--quiet", "--no-deps", "-w", target, ROOT],
        check=True,
    )
    return next(target.glob("statopys-*.whl")).name


def main() -> None:
    """Збирає ядро, копіює застосунок і створює `index.html`."""
    shutil.rmtree(SITE, ignore_errors=True)
    shutil.copytree(APP, SITE / "app", ignore=shutil.ignore_patterns("__pycache__"))
    wheel = build_wheel(SITE / "wheels")

    sources = sorted(path.relative_to(APP).as_posix() for path in APP.rglob("*.py"))
    build = {
        "entrypoint": "app.py",
        "requirements": browser_requirements(),
        "files": {source: {"url": f"./app/{source}"} for source in sources},
        "streamlitConfig": streamlit_config(),
        "wheel": f"./wheels/{wheel}",
    }
    template = (ROOT / "site/index.html").read_text("utf-8")
    page = template.replace("__BUILD__", json.dumps(build, ensure_ascii=False))
    (SITE / "index.html").write_text(page, "utf-8")


if __name__ == "__main__":
    main()
