# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

"""Errors raised by `inferpyproject`."""

from __future__ import annotations

import typing

if typing.TYPE_CHECKING:
    from collections.abc import Collection

    from inferpyproject import typedef


# enq: exceptions share the Error suffix, which ruff requires (N818)
# noqa-file: PYNUDGER43
# enq: errors pass their message to `Exception` with `super().__init__`
# noqa-file: PYNUDGER29


class InferpyprojectError(Exception):
    """Base class of all `inferpyproject` errors."""


class _SwitchError(InferpyprojectError):
    """Raised when `enable`/`disable` has a field that cannot be inferred."""

    def __init__(self, mode: typedef.Switch, unknown: Collection[str], available: Collection[str]) -> None:
        """Initialize the error.

        Args:
            mode:
                Name of the setting.
            unknown:
                Fields that cannot be inferred.
            available:
                Fields that can be inferred.
        """
        self.message = (
            f"{mode} of [tool.inferpyproject] has {sorted(unknown)}, use any of {sorted(available)}"
        )
        super().__init__(self.message)


class EnableError(_SwitchError):
    """Raised when `enable` has a field that cannot be inferred."""

    def __init__(self, unknown: Collection[str], available: Collection[str]) -> None:
        """Initialize the error.

        Args:
            unknown:
                Fields that cannot be inferred.
            available:
                Fields that can be inferred.
        """
        super().__init__("enable", unknown, available)


class DisableError(_SwitchError):
    """Raised when `disable` has a field that cannot be inferred."""

    def __init__(self, unknown: Collection[str], available: Collection[str]) -> None:
        """Initialize the error.

        Args:
            unknown:
                Fields that cannot be inferred.
            available:
                Fields that can be inferred.
        """
        super().__init__("disable", unknown, available)


class AuthorsOrderError(InferpyprojectError):
    """Raised when `authors_order` is not one of the orders."""

    def __init__(self, order: str, available: Collection[typedef.AuthorsOrder]) -> None:
        """Initialize the error.

        Args:
            order:
                Value of the setting.
            available:
                Values that can be used.
        """
        self.message = f"authors_order of [tool.inferpyproject] is {order!r}, use one of {sorted(available)}"
        super().__init__(self.message)
