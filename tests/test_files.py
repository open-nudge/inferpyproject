# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Metadata of built wheels, inferred from their files."""

from __future__ import annotations

import typing

import pytest

if typing.TYPE_CHECKING:
    from collections.abc import Callable, Collection

    import packaging.metadata

# enq: pytest requires the test_ prefix, which pynudger counts as a shared word
# noqa-file: PYNUDGER43

type Build = Callable[..., packaging.metadata.RawMetadata]
"""Creates a project from its options and builds the wheel."""

SRC = {"only-include": ["src"], "sources": ["src"]}
"""Config of a wheel with everything in `src`, not only `demo`."""
INIT = "src/demo/__init__.py"
"""Path to initialization file."""
PACKAGES = {
    "demo": {INIT},
    "main": {"src/main/__main__.py"},
    "module": {"src/module.py"},
    "parent": {"src/parent/__init__.py", "src/parent/sub/__init__.py"},
    "space.demo": {"src/space/demo/__init__.py"},
}
"""Files by the import name they give."""
KEYWORDS = {"cli": "src/demo/__main__.py", "typed": "src/demo/py.typed"}
"""File by the keyword it gives."""
STATUS, TYPED = "Development Status :: 5 - Production/Stable", "Typing :: Typed"
"""Classifiers of a typed package with version `1.X`."""


@pytest.mark.parametrize("package", (None, "a"))
@pytest.mark.parametrize("module", (None, "b"))
@pytest.mark.parametrize("main", (None, "c"))
@pytest.mark.parametrize("earlier", (None, "d"))
@pytest.mark.parametrize("body", ("", "\n\ne"))
# enq: every axis of the matrix is an argument of its own
def test_summary(  # noqa: PLR0913
    *, build: Build, package: str | None, module: str | None, main: str | None, earlier: str | None, body: str
) -> None:
    """The summary is the first line of the first docstring.

    Args:
        build:
            Builds the wheel.
        package:
            First line in `__init__.py`, `None` without a docstring.
        module:
            First line in `demo.py`, `None` without a docstring.
        main:
            First line in `__main__.py`, `None` without a docstring.
        earlier:
            Description set by an earlier hook.
        body:
            Rest of each docstring.
    """
    lines = {INIT: package, "src/demo.py": module, "src/demo/__main__.py": main}
    metadata = build(
        files=lines,
        docstrings={file: None if line is None else line + body for file, line in lines.items()},
        wheel=SRC,
        earlier=None if earlier is None else {"description": earlier},
    )
    assert metadata.get("summary") == (package or module or main or earlier)


@pytest.mark.parametrize("first", PACKAGES)
@pytest.mark.parametrize("second", PACKAGES)
def test_import_names(build: Build, first: str, second: str) -> None:
    """The import names are the packages and modules of the wheel.

    Args:
        build:
            Builds the wheel.
        first:
            Name of a package.
        second:
            Name of another package, or of the same one.
    """
    metadata = build(files=PACKAGES[first] | PACKAGES[second], wheel=SRC)
    assert metadata["import_names"] == sorted({first, second})


@pytest.mark.parametrize("cli", (set(), {"cli"}))
@pytest.mark.parametrize("typed", (set(), {"typed"}))
@pytest.mark.parametrize("earlier", (set(), {"mine", "typed"}))
def test_keywords(build: Build, cli: set[str], typed: set[str], earlier: set[str]) -> None:
    """The keywords come from files with a special name and an earlier hook.

    Args:
        build:
            Builds the wheel.
        cli:
            Keyword of `__main__.py`, empty without the file.
        typed:
            Keyword of `py.typed`, empty without the file.
        earlier:
            Keywords set by an earlier hook.
    """
    files = {INIT} | {KEYWORDS[keyword] for keyword in cli | typed}
    metadata = build(files=files, earlier={"keywords": sorted(earlier)})
    assert metadata.get("keywords", []) == sorted(cli | typed | earlier)


@pytest.mark.parametrize(
    ("files", "found"), (({INIT}, {STATUS}), ({INIT, KEYWORDS["typed"]}, {STATUS, TYPED}))
)
@pytest.mark.parametrize("exclude", (STATUS, TYPED, "Topic"))
def test_classifiers(build: Build, files: Collection[str], found: set[str], exclude: str) -> None:
    """The classifiers come from the version, `py.typed` and the config.

    Args:
        build:
            Builds the wheel.
        files:
            Paths of the files that exist.
        found:
            Classifiers of these files and the version.
        exclude:
            Classifier to omit, `Topic` is not an inferred one.
    """
    metadata = build(files=files, config={"classifier_excludes": [exclude]})
    assert set(metadata.get("classifiers", ())) == found - {exclude}
