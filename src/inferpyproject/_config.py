# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Settings of `[tool.inferpyproject]`.

`enable` and `disable` choose the fields to infer. Values are filtered with
regexes. `<name>` is `author_name`, `author_email`, `classifier` or `url` (the
label of a link, such as `Issues`):

- `<name>_includes`: only values with a match, all without the setting
- `<name>_excludes`: no values with a match, even if included
- `<name>_includes_extend`, `<name>_excludes_extend`: patterns to add to the
    default or to the setting without `_extend`, instead of replacing them

`authors_order` chooses the order of the authors.
"""

from __future__ import annotations

import functools
import re
import typing

import loadfig

from inferpyproject import exception, typedef

if typing.TYPE_CHECKING:
    import pathlib

    from collections.abc import Collection

Filtered = typing.Literal["author_name", "author_email", "classifier", "url"]
"""Values with `_includes` and `_excludes` settings."""


def fields(root: pathlib.Path, available: Collection[str]) -> set[str]:
    """Load the fields to infer.

    Settings, both with names of fields as in `dynamic`, e.g. `["urls"]`:

    - `enable`: fields to infer, all by default
    - `disable`: fields to omit from them, none by default

    Args:
        root:
            Project directory.
        available:
            Fields that can be inferred, all are enabled by default.

    Returns:
        The enabled fields.

    Raises:
        EnableError:
            If `enable` has another field.
        DisableError:
            If `disable` has another field.
    """
    settings = loadfig.config("inferpyproject", root)
    enable, disable = set(settings.get("enable", available)), set(settings.get("disable", ()))
    if unknown := enable.difference(available):
        raise exception.EnableError(unknown, available)
    if unknown := disable.difference(available):
        raise exception.DisableError(unknown, available)
    return enable - disable


def authors_order(root: pathlib.Path) -> typedef.AuthorsOrder:
    """Load the order of the authors.

    Setting `authors_order`: `alphabetical` by default, `_infer.authors`
    describes the others.

    Args:
        root:
            Project directory.

    Returns:
        The order.

    Raises:
        AuthorsOrderError:
            If `authors_order` is another value.
    """
    available = typing.get_args(typedef.AuthorsOrder)
    order = loadfig.config("inferpyproject", root).get("authors_order", "alphabetical")
    if order not in available:
        raise exception.AuthorsOrderError(order, available)
    return order


@functools.cache
def included(root: pathlib.Path, name: Filtered, value: str) -> bool:
    """Check whether a value is included, excludes win over includes.

    Args:
        root:
            Project directory.
        name:
            Start of the names of the settings.
        value:
            Value to search for the patterns.

    Returns:
        Whether to infer the value.
    """
    includes, excludes = _patterns(root, f"{name}_includes"), _patterns(root, f"{name}_excludes")
    return (not includes or any(re.search(pattern, value) for pattern in includes)) and not any(
        re.search(pattern, value) for pattern in excludes
    )


@functools.cache
def _patterns(root: pathlib.Path, name: str) -> tuple[str, ...]:
    """Load patterns, the default or the setting, with its extension.

    Args:
        root:
            Project directory.
        name:
            Name of the setting.

    Returns:
        The patterns.
    """
    defaults = {
        "author_email_excludes": (r"\[bot\]",),
        "author_name_excludes": ("(?i)renovate", "(?i)dependabot"),
    }
    settings = loadfig.config("inferpyproject", root)
    return (*settings.get(name, defaults.get(name, ())), *settings.get(f"{name}_extend", ()))
