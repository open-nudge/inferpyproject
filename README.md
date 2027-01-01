<!--
SPDX-FileCopyrightText: © 2025-2027 open-nudge <https://github.com/open-nudge>
SPDX-FileContributor: szymonmaszke <github@maszke.co>

SPDX-License-Identifier: Apache-2.0
-->

# inferpyproject

<!-- mkdocs remove start -->

<!-- enq: concise banner copy and link labels intentionally bypass prose rules -->

<!-- vale off -->

<!-- enq: badge markup contains generated URLs that cannot fit the line limit -->

<!-- pyml disable-num-lines 30 line-length-->

<p align="center">
    <em>Infer pyproject.toml metadata (authors, classifiers, and more) from files and git.</em>
</p>

<div align="center">

<a href="https://pypi.org/project/inferpyproject">![PyPI - Python Version](https://img.shields.io/pypi/v/inferpyproject?style=for-the-badge&label=release&labelColor=grey&color=blue)
</a>
<a href="https://pypi.org/project/inferpyproject">![Python Version from PEP 621 TOML](https://img.shields.io/python/required-version-toml?tomlFilePath=https%3A%2F%2Fraw.githubusercontent.com%2Fopen-nudge%2Finferpyproject%2Fmain%2Fpyproject.toml&style=for-the-badge&label=python&labelColor=grey&color=blue)
</a>
<a href="https://opensource.org/licenses/Apache-2.0">![License](https://img.shields.io/badge/License-Apache_2.0-blue?style=for-the-badge)
</a>
<a>![Coverage Hardcoded](https://img.shields.io/badge/coverage-100%25-green?style=for-the-badge)
</a>
<a href="https://scorecard.dev/viewer/?uri=github.com/open-nudge/inferpyproject">![OSSF-Scorecard Score](https://img.shields.io/ossf-scorecard/github.com/open-nudge/inferpyproject?style=for-the-badge&label=OSSF)
</a>

</div>

<p align="center">
✨ <a href="#features">Features</a>
🚀 <a href="#quick-start">Quick start</a>
📚 <a href="https://open-nudge.github.io/inferpyproject">Documentation</a>
🤝 <a href="#contribute">Contribute</a>
👍 <a href="https://github.com/open-nudge/inferpyproject/blob/main/ADOPTERS.md">Adopters</a>
📜 <a href="#legal">Legal</a>
</p>
<!-- enq: prose checking resumes after the intentionally concise banner -->
<!-- vale on -->

______________________________________________________________________

<!-- mkdocs remove end -->

## Features

__inferpyproject__ is a [Hatchling](https://hatch.pypa.io) plugin that
automatically finds the value for these fields in your `pyproject.toml`:

- __`authors`__: based on Git history, ordered alphabetically by default
- __`classifiers`__: for example, development status based on the version
- __`description`__: taken from first line of the package's `__init__.py`/`__main__.py`
- __`keywords`__: `typed` if `py.typed` exists, `cli` for `__main__.py`
- __`urls`__: taken from `origin`, for example repository, issues and
    changelog, or from `mkdocs.yml`

You can also write some entries of a field yourself and let
__inferpyproject__ add the rest, as [PEP 808](https://peps.python.org/pep-0808/)
allows [static and dynamic values together](#examples).

> [!TIP]
> All fields have good defaults, for example authors without bots. Adjust them in
> `[tool.inferpyproject]`.

## Quick start

### Installation

Add the plugin to the build requirements:

```toml
[build-system]
build-backend = "hatchling.build"
requires = ["hatchling", "inferpyproject"]
```

### Usage

List the fields to infer as `dynamic` and turn on the hook:

```toml
[project]
name = "example"
version = "1.0.0"
dynamic = ["authors", "classifiers", "description", "keywords", "urls"]

[tool.hatch.metadata.hooks.inferpyproject]
```

That is all you need!

> [!IMPORTANT]
> Without a docstring, other hooks can set the description, or it stays empty.

> [!CAUTION]
> A shallow `git clone` has incomplete authors. In GitHub Actions, set
> `fetch-depth: 0` of `actions/checkout` for releases.

### Examples

<details>
  <summary><b><big>Choose the fields</big></b></summary>
&nbsp;

The plugin infers every `dynamic` field. Leave some to other hooks with
`disable`, or list the ones to infer with `enable`:

```toml
[tool.inferpyproject]
disable = ["keywords"]
```

</details>

<details>
  <summary><b><big>Combine static and inferred values</big></b></summary>
&nbsp;

With [PEP 808](https://peps.python.org/pep-0808/) a field can have a static value
and be `dynamic` at the same time. Write the entries only you know and let the
plugin infer the others:

```toml
[project]
name = "example"
version = "1.0.0"
dynamic = ["authors", "classifiers", "description", "keywords", "urls"]
classifiers = ["Topic :: Software Development"]
keywords = ["metadata"]

[project.urls]
Issues = "https://example.com/support"
```

For a package with `py.typed` and an `origin` remote, the result is:

<!-- enq: rows of the table cannot be split to fit the line limit -->

<!-- pyml disable-num-lines 6 line-length-->

| Field         | Static                          | Inferred                                                         | Result                               |
| ------------- | ------------------------------- | ---------------------------------------------------------------- | ------------------------------------ |
| `classifiers` | `Topic :: Software Development` | `Development Status :: 5 - Production/Stable`, `Typing :: Typed` | All three                            |
| `keywords`    | `metadata`                      | `typed`                                                          | Both                                 |
| `urls`        | `Issues`                        | `Repository`, `Issues`                                           | Your `Issues`, inferred `Repository` |

- Static entries never change, the plugin adds the inferred ones to them.
- A static link replaces the inferred one with the same label.
- Static authors come first. Write the name and the email as in Git, or the
    list has the author twice.

</details>

<details>
  <summary><b><big>Order the authors</big></b></summary>
&nbsp;

The default order of the authors is by name, change it with `authors_order`:

```toml
[tool.inferpyproject]
authors_order = 'oldest'
```

- `alphabetical`: by name in any case, the default
- `frequency`: most commits first
- `newest`: by first commit, the latest newcomer first
- `oldest`: by first commit, the founder first

</details>

<details>
  <summary><b><big>Choose authors, classifiers and links</big></b></summary>
&nbsp;

Filter authors, classifiers and links with regular expressions. They can match
any part of the value:

```toml
[tool.inferpyproject]
# Added to the default
author_name_excludes_extend = ['semantic-release-bot']
# Instead of the default, set the status with another hook
classifier_excludes = ['Development Status']
# Leave out the link to the issues
url_excludes = ['Issues']
```

<!-- enq: rows of the table cannot be split to fit the line limit -->

<!-- pyml disable-num-lines 8 line-length-->

| Setting                 | Searched in         | Can be excluded                                         | Excluded by default                 |
| ----------------------- | ------------------- | ------------------------------------------------------- | ----------------------------------- |
| `author_name_excludes`  | Name                | Everyone with a commit that is not a merge              | `(?i)renovate` and `(?i)dependabot` |
| `author_email_excludes` | Email               | Everyone with a commit that is not a merge              | `\[bot\]`                           |
| `classifier_excludes`   | Whole classifier    | `Development Status :: ...` and `Typing :: Typed`       | Nothing                             |
| `url_excludes`          | Label, not the link | `Repository`, `Issues`, `Changelog` and `Documentation` | Nothing                             |

These rules apply to the settings:

- By default, the plugin includes everything not excluded.
- Each has an `_includes` counterpart, for example `author_email_includes`.
    It keeps only its matches, and excludes win over includes.
- Each of them with `_extend` suffix
    __adds to the patterns instead of replacing them__.
- Other fields have no patterns, omit them as a whole with `disable`.

</details>

<!-- mkdocs remove start -->

## Contribute

We welcome your contributions. Start here:

- [Code of Conduct](/CODE_OF_CONDUCT.md)
- [Contributing Guide](/CONTRIBUTING.md)
- [Roadmap](/ROADMAP.md)
- [Changelog](/CHANGELOG.md)
- [Report security vulnerabilities](/SECURITY.md)
- [Open an Issue](https://github.com/open-nudge/inferpyproject/issues)

## Legal

- _open-nudge_ licenses this project under the _Apache 2.0 License_ - see
    the [LICENSE](/LICENSE) file for details.
- _open-nudge_ holds the copyright of this project - each file
    includes its copyright notice.

<!-- mkdocs remove end -->
