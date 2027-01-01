# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Facts recorded by Git."""

from __future__ import annotations

import collections
import functools
import typing
import urllib.parse

import dulwich.errors
import dulwich.porcelain
import dulwich.refs
import dulwich.repo

if typing.TYPE_CHECKING:
    import pathlib

    from inferpyproject import typedef

type Author = tuple[str, str]
"""Name and email."""


def authors(root: pathlib.Path, order: typedef.AuthorsOrder) -> tuple[Author, ...] | None:
    """Read authors of the commits to a project, without merges.

    Args:
        root:
            Project directory.
        order:
            The `authors_order` setting.

    Returns:
        Names and emails unified by `.mailmap`, in this order, `None` without a
        commit.
    """
    repository = _repository(root)
    if repository is None or dulwich.refs.HEADREF not in repository.get_refs():  # No commits
        return None
    folder = dulwich.porcelain.path_to_tree_path(repository.path, root.resolve())
    paths = None if folder == b"." else [folder]
    with repository:
        commits = (entry.commit for entry in repository.get_walker(paths=paths))
        history = [_author(repository, commit.author) for commit in commits if len(commit.parents) <= 1]
    joined = dict.fromkeys(reversed(history))  # By first commit, the oldest first
    match order:
        case "frequency":
            people = (person for person, _ in collections.Counter(history).most_common())
        case "newest":
            people = reversed(joined)
        case "oldest":
            people = joined
        case _:
            people = sorted(joined, key=lambda person: person[0].casefold())
    return tuple(people) or None


def website(root: pathlib.Path) -> str | None:
    """Build the website of the repository from its `origin` remote.

    Args:
        root:
            Project directory.

    Returns:
        Its address without credentials, `None` without a public host.
    """
    repository = _repository(root)
    if repository is None:
        return None
    try:
        remote = repository.get_config().get(("remote", "origin"), "url").decode()
    except KeyError:
        return None
    if "://" in remote:
        url = urllib.parse.urlsplit(remote)
        # The port of a website is the one of HTTP, not of SSH
        host, path = url.netloc if url.scheme in {"http", "https"} else url.hostname or "", url.path
    else:
        host, _, path = remote.partition(":")
    host, path = host.rpartition("@")[2], path.strip("/").removesuffix(".git")
    # As in Git, a slash before the colon means a local path
    return f"https://{host}/{path}" if "." in host and "/" not in host and path else None


@functools.cache
def _repository(root: pathlib.Path) -> dulwich.repo.Repo | None:
    """Find the repository of a project, once for all facts.

    Args:
        root:
            Project directory.

    Returns:
        The repository, still usable when closed, `None` without one.
    """
    try:
        return dulwich.repo.Repo.discover(root)
    except dulwich.errors.NotGitRepository:
        return None


@functools.cache
def _author(repository: dulwich.repo.Repo, identity: bytes) -> Author:
    """Unify an author with `.mailmap`.

    Args:
        repository:
            Repository with the `.mailmap`, which can be missing.
        identity:
            Author of a commit, as `name <email>`.

    Returns:
        Name and email.
    """
    contact = dulwich.porcelain.check_mailmap(repository, identity)
    person = contact.decode(errors="replace").removesuffix(">")
    name, _, email = person.rpartition(" <")
    return name, email
