# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Contents of the wheel, as Hatchling selects them."""

from __future__ import annotations

import functools
import pathlib
import typing

import hatchling.builders.wheel
import hatchling.metadata.core


class _Metadata(hatchling.metadata.core.ProjectMetadata):
    """Metadata without hooks, which would run this one again."""

    @property
    @typing.override
    def core(self) -> hatchling.metadata.core.CoreMetadata:
        """Core metadata as written in `pyproject.toml`.

        Returns:
            The metadata, without values of hooks.
        """
        return hatchling.metadata.core.CoreMetadata(
            self.root, self.core_raw_metadata, self.hatch.metadata, self.context
        )


@functools.cache
def files(root: pathlib.Path) -> dict[pathlib.PurePath, pathlib.Path]:
    """List files of the wheel.

    Args:
        root:
            Project directory.

    Returns:
        Files of the project by their path in the wheel.
    """
    builder = hatchling.builders.wheel.WheelBuilder(f"{root}", metadata=_Metadata(f"{root}", None))
    return {
        pathlib.PurePath(file.distribution_path): pathlib.Path(file.path)
        for file in builder.recurse_selected_project_files()
    }


@functools.cache
def packages(root: pathlib.Path) -> tuple[pathlib.PurePath, ...]:
    """Find packages of the wheel, the top folders with Python files.

    Args:
        root:
            Project directory.

    Returns:
        Sorted paths in the wheel, those of single modules without `.py`.
    """
    found = {
        file.parent if file.parent.name else file.with_suffix("")
        for file in files(root)
        if file.suffix == ".py"
    }
    return tuple(sorted(package for package in found if found.isdisjoint(package.parents)))
