# About this build

This documentation was built on **2026-12-23 17:54 UTC** from commit 51871be on branch main, for **pyrompt 0.0.17** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 51871beaca926bc4ae6e55ba472d63a6fbd13a4c |
| Branch              | main                                     |
| Tags at this commit | 0.0.17                                   |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/pyrompt        |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/pyrompt                                                                |
| Run          | 51399078899                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 3a4732d437607e44c7e225be73a2c6310d6fb8ac (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                             |
|---------------|-----------------------------|
| theme         | auto (Sphinx theme shibuya) |
| accent        | #903a00                     |
| api_generator | autosummary                 |
| ignore        | tests/, scrap/, examples/   |
| agent_outputs | true                        |
| aggregates    | md                          |
| ai_artifacts  | true                        |

## Package on PyPI

Latest release: 0.0.17, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/addaix/pyrompt && cd pyrompt
git checkout 51871beaca926bc4ae6e55ba472d63a6fbd13a4c
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
