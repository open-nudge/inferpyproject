# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Hatchling metadata hook the tests run before inferpyproject."""

from __future__ import annotations

import typing

import hatchling.metadata.plugin.interface

# enq: Hatchling loads the hook from a file of its own
# noqa-file: PYNUDGER46


class Hook(hatchling.metadata.plugin.interface.MetadataHookInterface):
    """Sets the fields written in its own config."""

    @typing.override
    def update(self, metadata: dict[str, typing.Any]) -> None:
        """Update the metadata with the `metadata` table of the config.

        Args:
            metadata:
                The `[project]` table, updated in place.
        """
        metadata.update(self.config["metadata"])
