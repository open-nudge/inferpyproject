<!--
SPDX-FileCopyrightText: © 2025, 2027 open-nudge <https://github.com/open-nudge>
SPDX-FileContributor: szymonmaszke <github@maszke.co>

SPDX-License-Identifier: Apache-2.0
-->

# Developer documentation

## General

For the public-facing documentation, see the
[project's documentation](https://open-nudge.github.io/inferpyproject).

Read on for developer-specific documentation.

## Internal documentation

- `_infer.py` - a function per field, listed in `__all__` and named as the field.
    It takes the root of the project and the `[project]` table, and returns the
    value, or `None` to leave the field unset.
- `_hook.py` - the Hatchling metadata hook. Hatchling validates the values, and
    takes them from `PKG-INFO` when it builds from a source distribution.
- `_config.py` - the settings and their defaults, loaded with
    [loadfig](https://github.com/open-nudge/loadfig).
- `_git.py` - facts from the repository, read with
    [dulwich](https://www.dulwich.io) as builds can run without `git`.
- `_wheel.py` - files and packages of the wheel, as Hatchling selects them.
- `exception.py` - the errors, one for each setting that can be wrong.
- `typedef.py` - the types of the settings, shared with the tests.

The hook follows these rules to combine with static values and with other hooks:

1. Set only the enabled `dynamic` fields.
1. Add to lists and tables that are static or come from an earlier hook, but
    never change their entries ([PEP 808](https://peps.python.org/pep-0808/)).
1. Replace all other values.
1. Set a handled field without a value to an empty one, such as authors without
    `git`. Later hooks treat every set field as handled.
