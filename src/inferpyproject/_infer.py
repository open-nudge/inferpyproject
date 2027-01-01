# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Functions inferring fields, each named as its field."""

from __future__ import annotations

import ast
import typing

import packaging.version
import ruamel.yaml

from inferpyproject import _config, _git, _wheel

if typing.TYPE_CHECKING:
    import pathlib

__all__ = ["authors", "classifiers", "description", "import_names", "keywords", "urls"]

type Table = dict[str, typing.Any]
"""The `[project]` table."""

type StringMapping = dict[str, str]
"""Values by name, e.g. of an author."""


def authors(root: pathlib.Path, _: Table) -> list[StringMapping]:
    """Infer authors from the commits, by name.

    Included by default is everyone with a commit that is not a merge, except
    for bots.

    Settings, regexes searched in the name or the email:

    - `author_name_excludes`: names with `renovate` or `dependabot` by default,
        in any case
    - `author_email_excludes`: `[bot]` by default, Hatchling rejects such emails
    - `author_name_includes`, `author_email_includes`: everyone by default
    - any of them with `_extend` adds to the patterns instead of replacing them,
        e.g. `author_name_excludes_extend = ["semantic-release-bot"]`

    Setting `authors_order`, e.g. `authors_order = "oldest"`:

    - `alphabetical`: by name in any case, the default
    - `frequency`: most commits first
    - `newest`: by first commit, the latest newcomer first
    - `oldest`: by first commit, the founder first

    Args:
        root:
            Project directory.

    Returns:
        Names and emails, empty without a commit.
    """
    return [
        {"name": name, "email": email}
        for name, email in _git.authors(root, _config.authors_order(root)) or ()
        if _config.included(root, "author_name", name) and _config.included(root, "author_email", email)
    ]


def classifiers(root: pathlib.Path, metadata: Table) -> list[str]:
    """Infer classifiers from the version and `py.typed`.

    All are included by default:

    - `Development Status :: 3 - Alpha` for versions `0.0`,
        `Development Status :: 4 - Beta` for other `0.x`, and
        `Development Status :: 5 - Production/Stable` from `1`
    - `Typing :: Typed` for a package with `py.typed`

    Settings, regexes searched in the whole classifier:

    - `classifier_excludes`: none by default, `["Development Status"]` leaves
        the status out
    - `classifier_includes`: all by default
    - any of them with `_extend` adds to the patterns instead of replacing them

    Args:
        root:
            Project directory.
        metadata:
            The `[project]` table.

    Returns:
        Development status, and `Typing :: Typed` for a typed package.
    """
    major, minor = (*packaging.version.Version(metadata["version"]).release, 0)[:2]
    level = "5 - Production/Stable" if major else "4 - Beta" if minor else "3 - Alpha"
    found = [f"Development Status :: {level}"]
    if _has(root, "py.typed"):
        found.append("Typing :: Typed")
    return [classifier for classifier in found if _config.included(root, "classifier", classifier)]


def description(root: pathlib.Path, _: Table) -> str | None:
    """Infer description from the docstring of the package.

    Args:
        root:
            Project directory.

    Returns:
        First line of the first docstring, `None` without any.
    """
    files = _wheel.files(root)
    for package in _wheel.packages(root):
        for path in (package / "__init__.py", package.with_suffix(".py"), package / "__main__.py"):
            if path in files and (text := ast.get_docstring(ast.parse(files[path].read_bytes()))):
                return text.partition("\n")[0]
    return None


def import_names(root: pathlib.Path, _: Table) -> list[str] | None:
    """Infer import names from the packages of the wheel.

    Included are all folders and modules with Python files. Those added only by
    `force-include` or by build hooks are not seen.

    Args:
        root:
            Project directory.

    Returns:
        The names, `None` without a package.
    """
    return [".".join(package.parts) for package in _wheel.packages(root)] or None


def keywords(root: pathlib.Path, _: Table) -> list[str]:
    """Infer keywords from existing project files.

    Args:
        root:
            Project directory.

    Returns:
        `cli` for `__main__.py` and `typed` for `py.typed`.
    """
    files = {"cli": "__main__.py", "typed": "py.typed"}
    return [keyword for keyword, file in files.items() if _has(root, file)]


def urls(root: pathlib.Path, _: Table) -> StringMapping:
    """Infer urls from the repository and `mkdocs.yml`.

    All labels are included by default, if their source exists:

    - `Repository`: website of the `origin` remote
    - `Issues`: issues of this website
    - `Changelog`: `CHANGELOG.md`, or else `CHANGELOG`, on this website
    - `Documentation`: `site_url` of `mkdocs.yml`

    Settings, regexes searched in the label, not in the link:

    - `url_excludes`: none by default, `["Issues"]` leaves the issues out
    - `url_includes`: all by default
    - any of them with `_extend` adds to the patterns instead of replacing them

    Args:
        root:
            Project directory.

    Returns:
        Links by label.
    """
    links = {}

    if website := _git.website(root):
        links["Repository"] = website
        links["Issues"] = f"{website}/issues"

        for name in ("CHANGELOG", "CHANGELOG.md"):  # The last one wins
            if (root / name).is_file():
                links["Changelog"] = f"{website}/blob/HEAD/{name}"

    file = root / "mkdocs.yml"
    settings = ruamel.yaml.YAML().load(file) if file.exists() else None
    site = settings.get("site_url") if isinstance(settings, dict) else None
    if isinstance(site, str) and site:
        links["Documentation"] = f"{site}"
    return {label: link for label, link in links.items() if _config.included(root, "url", label)}


def _has(root: pathlib.Path, name: str) -> bool:
    """Check whether a package has a file.

    Args:
        root:
            Project directory.
        name:
            Name of the file.

    Returns:
        Whether any package has it.
    """
    return any(package / name in _wheel.files(root) for package in _wheel.packages(root))
