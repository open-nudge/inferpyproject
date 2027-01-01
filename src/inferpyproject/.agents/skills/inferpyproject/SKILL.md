---
# SPDX-FileCopyrightText: © 2026, 2027 open-nudge <https://github.com/open-nudge>
# SPDX-FileContributor: szymonmaszke <github@maszke.co>
#
# SPDX-License-Identifier: Apache-2.0

name: "inferpyproject"
description: >-
    Use when changing authors, description, keywords, classifiers or links of a
    project with the inferpyproject Hatchling hook.
license: "Apache-2.0"
metadata:
    author: "open-nudge"
    documentation: "https://open-nudge.github.io/inferpyproject"
    repository: "https://github.com/open-nudge/inferpyproject"
---

# inferpyproject

The hook sets fields listed in `dynamic` of `pyproject.toml`. Change their source,
do not repeat inferred values in `pyproject.toml`:

| Metadata | Source |
| --- | --- |
| `authors` | Git history without merges and bots, unify names with `.mailmap` |
| `description` | First line of the docstring of the package |
| Development status | Version of the project |
| `Typing :: Typed`, keyword `typed` | `py.typed` in the package |
| Keyword `cli` | `__main__.py` in the package |
| `import-names` | Packages in the wheel |
| `urls` | `origin` remote, `CHANGELOG.md` or `CHANGELOG`, and `site_url` of `mkdocs.yml` |

If the hook cannot infer an entry, write it as a static one and keep the field in
`dynamic` ([PEP 808](https://peps.python.org/pep-0808/), `hatchling>=1.34`), for
example `keywords = ["metadata"]`. The hook adds the inferred entries to it.
`description` is either static or `dynamic`, never both.

Adjust the inferred values in `[tool.inferpyproject]`:

- `disable = ["keywords"]` omits fields, `enable` lists the fields to infer
- `author_name_excludes_extend` and `author_email_excludes_extend` add regexes of
    authors to omit
- `authors_order` is `alphabetical` by default, or `frequency` (most commits
    first), `newest` or `oldest` (by first commit)
- `classifier_excludes = ["Development Status"]` omits classifiers
- `url_excludes = ["Issues"]` omits links by their label: `Repository`,
    `Issues`, `Changelog` or `Documentation`

See the [documentation](https://open-nudge.github.io/inferpyproject)
for the public API and examples.
