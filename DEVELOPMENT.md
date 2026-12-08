# Development and Validation

This repository contains the Publisher and the source material for The MaliMrav Library.

## Requirements

- Python 3.13 (the version used by continuous integration)
- Network access to the public GitHub API, used to discover project repositories, READMEs, and documentation entry points

## Set up a local environment

From the repository root:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the unit tests

```bash
python -m unittest discover -v
```

The unit tests mock GitHub API responses and do not require network access.

## Build the site

Run the same strict build used by continuous integration:

```bash
python -m mkdocs build --strict
```

To preview the site locally:

```bash
python -m mkdocs serve
```

The Publisher discovers repository metadata, the current README, and selected documentation entry points during the build. Those discovery requests require access to the public GitHub API.

An optional `GITHUB_TOKEN` environment variable can be set to a personal access token with read access to the participating public repositories. This raises the GitHub API rate limit available to the build. Do not commit tokens or place them in source files.

## Continuous integration

The `Library CI` workflow runs for pull requests targeting `main`, pushes to `main`, and manual dispatches.

It installs the pinned dependencies, runs the complete unit-test suite, and performs a strict MkDocs build. It validates the site but does not publish or deploy it.

For higher GitHub API limits in Actions, configure the optional `LIBRARY_READ_TOKEN` repository secret with a token that can read the participating public repositories. Without that secret, the build uses anonymous public API access.
