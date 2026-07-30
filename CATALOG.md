# CATALOG

# The Library Catalogue

The catalogue is the Library's index of projects. It belongs to the
Library---not to the individual repositories.

Its purpose is to tell the publisher **what** to publish, not **how**
the project is implemented.

## Philosophy

Every project owns its source code and documentation.

The Library owns discovery and presentation.

## Catalogue Entry

A catalogue entry is a small YAML document.

Example:

``` yaml
id: telemetry
title: Telemetry
repository: https://github.com/MaliMrav/Telemetry
tagline: Embedded observability that teaches architecture through firmware.
featured: true
```

## Required Fields

-   `id` -- Stable identifier.
-   `title` -- Human-readable name.
-   `repository` -- Git repository URL.

## Optional Fields

-   `tagline`
-   `featured`
-   `category`
-   `order`

Future metadata may be added without breaking existing entries.

## Publisher Responsibilities

The publisher may infer:

-   Documentation root (`docs/`)
-   Project README
-   `mkdocs.yml`
-   Release metadata

The catalogue intentionally avoids duplicating information already owned
by the project.

## Design Goal

The catalogue should remain small, stable and human-readable.

If a value can be discovered from the project itself, it should not be
repeated here.
