# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Types of the settings in `[tool.inferpyproject]`."""

from __future__ import annotations

import typing

AuthorsOrder = typing.Literal["alphabetical", "frequency", "newest", "oldest"]
"""Values of `authors_order`."""

Switch = typing.Literal["enable", "disable"]
"""Settings which turn the inference of fields on or off."""
