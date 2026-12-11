"""Tests for source and portable executable path management."""

import sys
from pathlib import Path

from config import paths


# Verify that normal Python execution is not detected as frozen.
def test_source_mode_detection(monkeypatch):

    monkeypatch.delattr(sys, "frozen", raising=False)

    assert paths.is_frozen() is False


# Verify that frozen executable mode is detected correctly.
def test_frozen_mode_detection(monkeypatch):

    monkeypatch.setattr(sys, "frozen", True, raising=False)

    assert paths.is_frozen() is True


# Verify that an explicitly disabled frozen flag is respected.
def test_disabled_frozen_flag(monkeypatch):

    monkeypatch.setattr(sys, "frozen", False, raising=False)

    assert paths.is_frozen() is False


# Verify that source mode resolves the original project root.
def test_source_project_root(monkeypatch):

    monkeypatch.delattr(sys, "frozen", raising=False)

    expected = Path(paths.__file__).resolve().parent.parent

    assert paths.get_project_root() == expected


# Verify that frozen mode resolves the executable directory.
def test_frozen_project_root(monkeypatch, tmp_path):

    executable = tmp_path / "SEO Insight.exe"

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(executable))

    assert paths.get_project_root() == tmp_path.resolve()


# Verify that frozen mode ignores the internal bundle directory.
def test_frozen_root_ignores_internal_directory(
    monkeypatch,
    tmp_path,
):

    executable = tmp_path / "SEO Insight.exe"
    internal_directory = tmp_path / "_internal"

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(executable))
    monkeypatch.setattr(
        sys,
        "_MEIPASS",
        str(internal_directory),
        raising=False,
    )

    assert paths.get_project_root() == tmp_path.resolve()


# Verify that source mode does not depend on the working directory.
def test_source_root_independent_of_working_directory(
    monkeypatch,
    tmp_path,
):

    monkeypatch.delattr(sys, "frozen", raising=False)

    expected = paths.get_project_root()

    monkeypatch.chdir(tmp_path)

    assert paths.get_project_root() == expected


# Verify that a relocated portable application resolves its new root.
def test_relocated_portable_application(monkeypatch, tmp_path):

    relocated_directory = tmp_path / "Relocated SEO Insight"
    relocated_directory.mkdir()

    executable = relocated_directory / "SEO Insight.exe"

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(executable))
    monkeypatch.chdir(tmp_path)

    assert paths.get_project_root() == relocated_directory.resolve()


# Verify that application modules share the same central root.
def test_central_project_root_consistency():

    from config.settings import PROJECT_ROOT as settings_root
    from src.presentation.localization import (
        PROJECT_ROOT as localization_root,
    )
    from src.analysis.seo_opportunities.ctr.reporting import (
        PROJECT_ROOT as reporting_root,
    )

    assert (
        paths.PROJECT_ROOT
        == settings_root
        == localization_root
        == reporting_root
    )