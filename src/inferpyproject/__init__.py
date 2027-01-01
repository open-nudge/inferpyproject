# SPDX-FileCopyrightText: © 2025-2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Infer pyproject.toml metadata from files and git.

This covers authors, classifiers, and more.
"""

from __future__ import annotations

from importlib.metadata import version as _version

__version__ = _version("inferpyproject")
"""Current inferpyproject version."""

__all__: list[str] = [
    "__version__",
]
