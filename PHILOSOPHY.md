# PHILOSOPHY

# The MaliMrav Library

> **Helping curious people understand why.**

## Why the Library Exists

Software projects often become islands.

Each repository has its own documentation, history, philosophy and
roadmap. Over time those ideas become fragmented, duplicated, or simply
forgotten.

The **MaliMrav Library** exists to reverse that perspective.

Rather than treating software as a collection of unrelated repositories,
it presents them as a connected body of work---a library of ideas
expressed through software.

**Projects are the books.**

**The Library is the bookshelf.**

The Library does not exist to replace GitHub.

It exists to provide a coherent place where readers can discover
projects, understand the thinking behind them, and explore the
architectural ideas that connect them.

------------------------------------------------------------------------

# Core Principles

## Architecture Precedes Implementation

Every significant implementation should begin with architecture.

The Library itself follows this rule. Its philosophy and architecture
define the system; the publishing pipeline merely implements it.

------------------------------------------------------------------------

## Every Project Owns Its Documentation

Each repository remains the canonical source for its own documentation.

The Library never becomes the source of truth.

Instead, it publishes documentation from each project into a unified
reading experience.

This ensures:

-   One source of truth.
-   No duplicated documentation.
-   Independent repositories.
-   Consistent publishing.

------------------------------------------------------------------------

## The Library Publishes

Repositories author.

The Library publishes.

That separation is intentional.

A project should never need to know that the Library exists.

The relationship is one-way:

``` text
Project
    │
    ▼
Library
    │
    ▼
Readers
```

------------------------------------------------------------------------

## The Catalogue is the Index

The Library maintains a catalogue, not copies of projects.

The catalogue describes what exists.

The projects provide the content.

This keeps the publishing system lightweight, scalable and maintainable.

------------------------------------------------------------------------

## Ideas Outlive Code

Software changes.

Ideas endure.

Many repositories may share the same architectural principles. Rather
than duplicating those ideas across projects, the Library gives them a
permanent home.

A principle should be written once, referenced often, and refined over
time.

------------------------------------------------------------------------

## The Reader Comes First

Documentation is not written to satisfy a build system.

It is written for people.

Every page should answer one question:

> **Why?**

Before describing *how* something works, explain *why* it exists.

------------------------------------------------------------------------

# What the Library Is

The Library is:

-   A publishing platform.
-   A curated collection of software projects.
-   A home for architectural thinking.
-   A place to explore ideas through working software.
-   A single entry point into the MaliMrav ecosystem.

------------------------------------------------------------------------

# What the Library Is Not

The Library is not:

-   A monorepo.
-   A wiki.
-   A backup of project documentation.
-   A replacement for GitHub.
-   A collection of copied Markdown files.

------------------------------------------------------------------------

# The Mission

The mission of the MaliMrav Library is simple:

> **Help curious people understand why.**

Everything else---repositories, documentation, tooling, automation, and
publishing---exists in service of that goal.
