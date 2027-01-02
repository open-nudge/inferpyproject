# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Hatchling metadata hook inferring dynamic fields."""

from __future__ import annotations

import pathlib
import typing

import hatchling.metadata.plugin.interface
import hatchling.plugin

from inferpyproject import _config, _infer

if typing.TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

type Value = str | Sequence[object] | Mapping[str, object]
"""Value of a field."""


# enq: the class and its registration share the word hook
class Hook(hatchling.metadata.plugin.interface.MetadataHookInterface):  # noqa: PYNUDGER43
    """Infers dynamic fields, hooks after it can add to them."""

    PLUGIN_NAME = "inferpyproject"

    @typing.override
    def update(self, metadata: dict[str, typing.Any]) -> None:
        """Update dynamic fields with the inferred values.

        Args:
            metadata:
                The `[project]` table, updated in place.
        """
        root = pathlib.Path(self.root)
        # enq: `__all__` lists the functions, each named as its field
        functions = {name.replace("_", "-"): getattr(_infer, name) for name in _infer.__all__}  # noqa: PYNUDGER28, PYNUDGER29
        for field in sorted(_config.fields(root, functions).intersection(metadata["dynamic"])):
            if (value := functions[field](root, metadata)) is not None:
                metadata[field] = _merge(metadata.get(field), value)


# enq: overloads only add types to the function below, which has the docstring
# noqa-start: PYNUDGER34, PYNUDGER36, PYNUDGER37, PYNUDGER43
@typing.overload
def _merge[T](old: Sequence[T] | None, new: list[T]) -> list[T]: ...
@typing.overload
def _merge[T](old: Mapping[str, T] | None, new: dict[str, T]) -> dict[str, T]: ...
@typing.overload
def _merge(old: str | None, new: str) -> str: ...
def _merge(old: Value | None, new: Value) -> Value:
    """Merge lists and tables with those already set, replace strings.

    Entries already set never change, Hatchling rejects it for static ones.

    Args:
        old:
            Static value or the one of an earlier hook, `None` without any.
        new:
            Value of this hook.

    Returns:
        The value for both.
    """
    match old, new:
        case dict(), dict():
            return new | old  # Entries already set win
        case list(), list():
            return [*old, *(value for value in new if value not in old)]
        case _:
            return new


# noqa-end: PYNUDGER34, PYNUDGER36, PYNUDGER37, PYNUDGER43


@hatchling.plugin.hookimpl
# enq: Hatchling finds this function by its name
def hatch_register_metadata_hook() -> type[Hook]:  # noqa: PYNUDGER16, PYNUDGER19, PYNUDGER43
    """Register the metadata hook in Hatch.

    Returns:
        The hook class.
    """
    return Hook
