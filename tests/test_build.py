# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Metadata of built wheels, inferred from the version and the config."""

from __future__ import annotations

import itertools
import typing

import hypothesis
import pytest

from hypothesis import strategies as st

from inferpyproject import exception

if typing.TYPE_CHECKING:
    from collections.abc import Callable, Collection

    import packaging.metadata

    from inferpyproject import typedef

# enq: pytest requires the test_ prefix, which pynudger counts as a shared word
# noqa-file: PYNUDGER43

type Build = Callable[..., packaging.metadata.RawMetadata]
"""Creates a project from its options and builds the wheel."""

FIELDS = {
    "authors": "author_email",
    "classifiers": "classifiers",
    "description": "summary",
    "import-names": "import_names",
    "keywords": "keywords",
    "urls": "project_urls",
}
"""Name in the metadata by the name in `pyproject.toml`."""


# Only small numbers, or Hypothesis rarely generates `0` as the first one
@hypothesis.given(major=st.integers(0, 9), minor=st.integers(0, 9))
def test_version(build: Build, major: int, minor: int) -> None:
    """The version sets the development status.

    Args:
        build:
            Builds the wheel.
        major:
            First number, stable from `1`.
        minor:
            Second number, beta from `1` if the first is `0`.
    """
    if major:
        status = "5 - Production/Stable"
    elif minor:
        status = "4 - Beta"
    else:
        status = "3 - Alpha"
    metadata = build(version=f"{major}.{minor}")
    assert metadata["classifiers"] == [f"Development Status :: {status}"]


@pytest.mark.parametrize("enable", (tuple(FIELDS), *itertools.combinations(FIELDS, 2)))
@pytest.mark.parametrize("disable", ((), *itertools.combinations(FIELDS, 1)))
def test_config(build: Build, enable: Collection[str], disable: Collection[str]) -> None:
    """The config chooses the inferred fields.

    Args:
        build:
            Builds the wheel.
        enable:
            Names of the fields to infer.
        disable:
            Names of the fields to omit from them.
    """
    metadata = build(
        files={"src/demo/__init__.py", "src/demo/__main__.py"},
        docstrings={"src/demo/__init__.py": "a"},
        config={"enable": enable, "disable": disable},
        authors=(("a", "a@b.c"),),
        remote="https://github.com/a/b",
    )
    found = metadata.keys() - {"dynamic", "metadata_version", "name", "version"}
    assert found == {FIELDS[field] for field in enable if field not in disable}


@pytest.mark.parametrize(
    ("setting", "value", "error"),
    (
        ("enable", ["author"], exception.EnableError),
        ("disable", ["author"], exception.DisableError),
        ("authors_order", "author", exception.AuthorsOrderError),
    ),
)
def test_config_unknown(
    build: Build,
    setting: typedef.Switch | typing.Literal["authors_order"],
    value: str | Collection[str],
    error: type[exception.InferpyprojectError],
) -> None:
    """The config fails the build with an unknown field or order.

    Args:
        build:
            Builds the wheel.
        setting:
            Name of the setting.
        value:
            Unknown value, a list for the settings that take one.
        error:
            Error of the setting.
    """
    with pytest.raises(error, match="'author'"):
        _ = build(config={setting: value})
