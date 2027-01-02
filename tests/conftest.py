# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Fixture `build` creates a project from its options and builds the wheel.

Options are arguments of `build` and not fixtures, as Hypothesis runs a test
with many inputs, but pytest creates its fixtures only once.
"""

from __future__ import annotations

import contextlib
import pathlib
import typing
import zipfile

import dulwich.porcelain
import hatchling.build
import packaging.metadata
import ruamel.yaml
import tomli_w

import hypothesis
import pytest

if typing.TYPE_CHECKING:
    from collections.abc import Callable, Collection, Iterable, Mapping

# enq: helpers are named after what they create, conftest.py is one module
# noqa-file: PYNUDGER43
# enq: `build` is the only fixture, the helpers are internal
# noqa-file: PYNUDGER46

# enq: the first build of a run exceeds hypothesis's deadline
hypothesis.settings.register_profile("inferpyproject", deadline=None)
hypothesis.settings.load_profile("inferpyproject")

type Person = tuple[str, str]
"""Name and email."""

type Table = Mapping[str, object]
"""Table of a config file."""


@pytest.fixture(scope="session")
def build(tmp_path_factory: pytest.TempPathFactory) -> Callable[..., packaging.metadata.RawMetadata]:
    """Build the wheel of a project, as pip and uv do.

    Args:
        tmp_path_factory:
            Creates a directory for each project.

    Returns:
        Function creating the project, building its wheel and returning the
        metadata.
    """

    # enq: every option of a project is an argument of its own
    def inner(  # noqa: PLR0913
        *,
        files: Collection[str] | None = None,
        docstrings: Mapping[str, str | None] | None = None,
        site: str | None = None,
        config: Table | None = None,
        version: str = "1",
        wheel: Table | None = None,
        earlier: Table | None = None,
        authors: Iterable[Person] | None = None,
        remote: str | None = None,
        mailmap: str | None = None,
    ) -> packaging.metadata.RawMetadata:
        """Build the wheel with the installed plugin.

        Args:
            files:
                Paths of the files that exist, by default a package with only
                `__init__.py`.
            docstrings:
                Docstring by path, `None` or left out for `files` without one.
            site:
                The `site_url` of `mkdocs.yml`, by default there is no such
                file.
            config:
                The `[tool.inferpyproject]` table, empty by default.
            version:
                Version of the project.
            wheel:
                The `[tool.hatch.build.targets.wheel]` table, empty by default
                to let Hatchling find the package.
            earlier:
                Fields set by a hook before inferpyproject, by default there is
                no such hook.
            authors:
                Name and email for each commit, by default there is no
                repository. It has no commits if this is empty.
            remote:
                URL of `origin`, by default the repository has no remote.
            mailmap:
                Text of `.mailmap`, by default the repository has no such file.

        Returns:
            The metadata, without missing fields.
        """
        root = tmp_path_factory.mktemp("build")
        _python(root, {"src/demo/__init__.py"} if files is None else files, docstrings)
        _pyproject(root, config, version, wheel, earlier)
        if site is not None:
            _mkdocs(root, site)
        if authors is not None:
            _repository(root, authors, remote, mailmap)
        with contextlib.chdir(root):
            name = hatchling.build.build_wheel(f"{root}")
        [file] = zipfile.Path(root / name).glob("*.dist-info/METADATA")
        metadata, _ = packaging.metadata.parse_email(file.read_bytes())
        return metadata

    return inner


def _python(root: pathlib.Path, files: Collection[str], docstrings: Mapping[str, str | None] | None) -> None:
    """Create Python files of the project, and others that only have to exist.

    Args:
        root:
            Root of the project.
        files:
            Paths from the root, those without a docstring are empty. They use
            `/`, which `pathlib` accepts on Windows too.
        docstrings:
            Docstring by path, `None` for a file without one, or for all.
    """
    for file in files:
        path = root / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    if docstrings is not None:
        for file, docstring in docstrings.items():
            if docstring is not None:
                _ = (root / file).write_text(f'"""{docstring}"""', encoding="utf-8")


# enq: every helper creates one part of the project, this one is a short file
def _mkdocs(root: pathlib.Path, site: str) -> None:  # noqa: PYNUDGER37
    """Create `mkdocs.yml` in the root.

    Args:
        root:
            Root of the project.
        site:
            The `site_url`.
    """
    ruamel.yaml.YAML().dump({"site_url": site}, root / "mkdocs.yml")


def _pyproject(
    root: pathlib.Path, config: Table | None, version: str, wheel: Table | None, earlier: Table | None
) -> None:
    """Create `pyproject.toml` with every field as `dynamic`.

    Args:
        root:
            Root of the project.
        config:
            The `[tool.inferpyproject]` table, `None` for an empty one.
        version:
            Version of the project.
        wheel:
            The `[tool.hatch.build.targets.wheel]` table, `None` for an empty
            one.
        earlier:
            Fields set by a hook before inferpyproject, `None` for no such hook.
    """
    script = pathlib.Path(__file__).with_name("hook.py")
    custom = {} if earlier is None else {"custom": {"path": f"{script}", "metadata": earlier}}
    table = {
        "project": {
            "name": "demo",
            "version": version,
            "dynamic": ["authors", "classifiers", "description", "import-names", "keywords", "urls"],
        },
        "tool": {
            "hatch": {
                "build": {"targets": {"wheel": {} if wheel is None else wheel}},
                "metadata": {"hooks": custom | {"inferpyproject": {}}},
            },
            "inferpyproject": {} if config is None else config,
        },
    }
    _ = (root / "pyproject.toml").write_text(tomli_w.dumps(table), encoding="utf-8")


def _repository(
    root: pathlib.Path, authors: Iterable[Person], remote: str | None, mailmap: str | None
) -> None:
    """Create a Git repository in the root, without `git` installed.

    Args:
        root:
            Root of the project.
        authors:
            Name and email for each commit.
        remote:
            URL of `origin`, `None` to leave it out.
        mailmap:
            Text of `.mailmap`, `None` to leave the file out.
    """
    dulwich.porcelain.init(root).close()
    if remote is not None:
        dulwich.porcelain.remote_add(root, "origin", remote)
    if mailmap is not None:
        _ = (root / ".mailmap").write_text(mailmap, encoding="utf-8")
    for name, email in authors:
        # Your Git config can turn signing on, which would ask for your key
        _ = dulwich.porcelain.commit(root, message="a", author=f"{name} <{email}>".encode(), sign=False)
