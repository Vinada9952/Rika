"""Cohérence version / packaging : une seule version, fichiers de build valides."""
import re
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

import Rika

ROOT = Path(__file__).resolve().parent.parent


def test_version_format():
    assert re.fullmatch(r"\d+\.\d+\.\d+", Rika.__version__)


def test_changelog_mentions_current_version():
    assert f"## v{Rika.__version__}" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")


def test_pyproject_reads_version_from_rika_py():
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert "version" in data["project"]["dynamic"]
    assert data["tool"]["hatch"]["version"]["path"] == "Rika.py"
    assert data["project"]["authors"] == [{"name": "yolezz"}]


def test_wix_source_is_well_formed():
    tree = ET.parse(ROOT / "setup" / "packaging" / "windows" / "rika.wxs")
    assert tree.getroot().tag.endswith("Wix")


def test_nfpm_template_is_valid_yaml_with_placeholders():
    yaml = pytest.importorskip("yaml")
    text = (ROOT / "setup" / "packaging" / "linux" / "nfpm.yaml").read_text(encoding="utf-8")
    data = yaml.safe_load(text.replace("${VERSION}", "1.0.0"))
    assert data["name"] == "rika" and data["version"] == "1.0.0"


def test_workflows_are_valid_yaml():
    yaml = pytest.importorskip("yaml")
    for workflow in (ROOT / ".github" / "workflows").glob("*.yml"):
        data = yaml.safe_load(workflow.read_text(encoding="utf-8"))
        assert "jobs" in data, workflow.name


def test_no_secrets_in_repository_templates():
    for path in (ROOT / "docs").rglob("*.md"):
        assert "sk-" not in path.read_text(encoding="utf-8"), path
