"""Перевіряє, що ядро працює на зафіксованих версіях бібліотек."""

from scripts.build_site import browser_requirements
from statopys.environment import versions


def test_installed_versions_match_constraints() -> None:
    installed = {f"{name}=={version}" for name, version in versions().items()}

    assert set(browser_requirements()) <= installed
