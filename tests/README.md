<!--
SPDX-FileCopyrightText: © 2025, 2027 open-nudge <https://github.com/open-nudge>
SPDX-FileContributor: szymonmaszke <github@maszke.co>

SPDX-License-Identifier: Apache-2.0
-->

# Tests of inferpyproject

- `test_smoke.py` - generic
    [smoke tests](https://grafana.com/blog/2024/01/30/smoke-testing/)
    to check if the package is importable
- `test_files.py` - metadata inferred from the files of a project
- `test_git.py` - metadata inferred from `git`
- `test_build.py` - metadata inferred from package version and the config
- `conftest.py` - the `build` fixture. It creates a project and its `git`
    repository from the options of each call and builds the wheel
- `hook.py` - Hatchling metadata hook that a project can run before
    inferpyproject

All except the smoke tests build a project with the installed plugin and check
the metadata of its wheel.
