# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Metadata of built wheels, inferred from their repository."""

from __future__ import annotations

import email.utils
import itertools
import typing

import hypothesis
import pytest

from hypothesis import strategies as st

if typing.TYPE_CHECKING:
    from collections.abc import Callable, Collection, Mapping

    import packaging.metadata

    from inferpyproject import typedef

# enq: pytest requires the test_ prefix, which pynudger counts as a shared word
# noqa-file: PYNUDGER43

type Build = Callable[..., packaging.metadata.RawMetadata]
"""Creates a project from its options and builds the wheel."""

PEOPLE = ("a", "b", "c", "renovate")
"""Names of the authors in `test_authors_config`."""


@pytest.mark.parametrize(
    "host",
    ("git@github.com:", "https://github.com/", "https://user:token@github.com/", "ssh://git@github.com:22/"),
)
@pytest.mark.parametrize("path", ("a/b", "a/b.git"))
@pytest.mark.parametrize("changelog", ("CHANGELOG", "CHANGELOG.md"))
@pytest.mark.parametrize("exclude", ("Repository", "Issues", "Changelog", "Documentation", "Homepage"))
def test_urls(
    build: Build, host: str, path: str, changelog: typing.Literal["CHANGELOG", "CHANGELOG.md"], exclude: str
) -> None:
    """The urls come from the remote, without credentials, and from files.

    Args:
        build:
            Builds the wheel.
        host:
            Start of the URL of `origin`.
        path:
            End of the URL of `origin`.
        changelog:
            Path of the changelog.
        exclude:
            Label to omit, `Homepage` is not an inferred one.
    """
    earlier = {"Homepage": "https://b.c", "Issues": "https://b.c/issues"}
    links = {
        "Repository": "https://github.com/a/b",
        "Issues": "https://github.com/a/b/issues",
        "Changelog": f"https://github.com/a/b/blob/HEAD/{changelog}",
        "Documentation": "https://a.b",
    }
    metadata = build(
        files={"src/demo/__init__.py", changelog},
        site=links["Documentation"],
        config={"url_excludes": [exclude]},
        earlier={"urls": earlier},
        authors=(),
        remote=host + path,
    )
    _ = links.pop(exclude, None)
    assert metadata["project_urls"] == links | earlier


@pytest.mark.parametrize("remote", (None, "../b"))
@pytest.mark.parametrize("links", ({}, {"Documentation": "https://a.b"}))
def test_urls_private(build: Build, remote: str | None, links: Mapping[str, str]) -> None:
    """The urls of a private repository are only those of other sources.

    Args:
        build:
            Builds the wheel.
        remote:
            URL of `origin`, `None` without one.
        links:
            Links by label that do not need a public repository.
    """
    metadata = build(
        files={"src/demo/__init__.py", "CHANGELOG.md"},
        site=links.get("Documentation"),
        authors=(),
        remote=remote,
    )
    assert metadata.get("project_urls", {}) == links


# Every input creates a repository and a wheel
@hypothesis.settings(max_examples=20)
@hypothesis.given(
    name=st.text(st.characters(categories=("L",)), min_size=1),
    # dulwich cuts a line of `.mailmap` at `#` and fails to read the rest
    address=st.emails().filter(lambda address: "#" not in address),
)
def test_authors(build: Build, name: str, address: str) -> None:
    """Authors are people without bots, unified by `.mailmap`.

    Args:
        build:
            Builds the wheel.
        name:
            Name of a person with two commits.
        address:
            Email of this person, one of the commits has an old one.
    """
    first, second = (name, address), ("b", "b@b.c")
    bots = (("Renovate", "r@b.c"), ("dependabot", "d@b.c"), ("x", "x[bot]@b.c"))
    metadata = build(
        authors=((name, f"old{address}"), first, second, *bots),
        mailmap=f"{name} <{address}> <old{address}>",
    )
    assert set(email.utils.getaddresses([metadata["author_email"]])) == {first, second}


@pytest.mark.parametrize(
    ("config", "names"),
    (
        ({}, "aBc"),
        ({"authors_order": "alphabetical"}, "aBc"),
        ({"authors_order": "frequency"}, "acB"),
        ({"authors_order": "newest"}, "Bac"),
        ({"authors_order": "oldest"}, "caB"),
    ),
)
def test_authors_order(build: Build, config: Mapping[str, typedef.AuthorsOrder], names: str) -> None:
    """The config chooses the order of the authors, by name without it.

    Args:
        build:
            Builds the wheel.
        config:
            The `[tool.inferpyproject]` table.
        names:
            Names of the authors in this order, a letter for each.
    """
    metadata = build(
        config=config,
        # From the oldest commit, every order is different
        authors=[(name, f"{name}@b.c") for name in "caaacB"],
    )
    found = [name for name, _ in email.utils.getaddresses([metadata["author_email"]])]
    assert found == list(names)


@pytest.mark.parametrize("includes", tuple(itertools.combinations(PEOPLE, 3)))
@pytest.mark.parametrize("exclude", PEOPLE)
@pytest.mark.parametrize(("extend", "default"), (("", set()), ("_extend", {"renovate"})))
def test_authors_config(
    build: Build,
    includes: Collection[str],
    exclude: str,
    extend: typing.Literal["", "_extend"],
    default: set[str],
) -> None:
    """The config chooses the authors, excludes win over includes.

    Args:
        build:
            Builds the wheel.
        includes:
            Names of the people to infer.
        exclude:
            Name of a person to omit.
        extend:
            End of the names of the settings, empty to replace the default.
        default:
            Names of the people the default still leaves out.
    """
    metadata = build(
        config={
            f"author_name_includes{extend}": [f"^{name}" for name in includes],
            f"author_name_excludes{extend}": [f"^{exclude}"],
        },
        authors=[(name, f"{name}@b.c") for name in PEOPLE],
    )
    names = {name for name, _ in email.utils.getaddresses([metadata["author_email"]])}
    assert names == set(includes) - {exclude} - default
