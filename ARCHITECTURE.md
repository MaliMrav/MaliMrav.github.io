# ARCHITECTURE

# The MaliMrav Library

> *Projects are the books. The Library is the bookshelf.*

## Purpose

The MaliMrav Library is a publishing platform that presents a unified
body of work while allowing every project to remain autonomous.

Repositories own their source code and documentation.

The Library owns discovery, presentation, navigation and publishing.

This separation is deliberate and forms the architectural boundary of
the system.

------------------------------------------------------------------------

# Architectural Principles

1.  Architecture precedes implementation.
2.  Every project owns its own documentation.
3.  The Library never becomes the source of truth.
4.  The publishing pipeline is reproducible and deterministic.
5.  The reader's experience takes precedence over repository structure.

------------------------------------------------------------------------

# High-Level Architecture

``` text
                        Readers
                           │
                           ▼
                The MaliMrav Library
                (Presentation Layer)
                           │
                           ▼
                  Publishing Pipeline
                 (build-library.py)
                           │
                           ▼
                     Library Catalogue
                     (catalog/*.yml)
                           │
                           ▼
                 Source Repositories
```

Each layer has a single responsibility.

------------------------------------------------------------------------

# Architectural Layers

## Presentation Layer

The Presentation Layer is the generated documentation site.

Responsibilities:

-   Unified navigation
-   Search
-   Cross-project linking
-   Consistent visual design
-   Reading experience

This layer knows nothing about Git repositories.

------------------------------------------------------------------------

## Publishing Layer

Implemented by `build-library.py`.

Responsibilities:

-   Read the catalogue.
-   Retrieve project documentation.
-   Assemble an ephemeral documentation tree.
-   Generate navigation.
-   Invoke MkDocs.

The publishing layer never edits project documentation.

It only publishes.

------------------------------------------------------------------------

## Catalogue Layer

The catalogue is the Library's index.

Each catalogue entry identifies a project and provides the metadata
required to publish it.

Typical information includes:

-   Project identifier
-   Repository location
-   Display title
-   Short description
-   Publishing preferences

The catalogue belongs to the Library.

It does not belong to individual projects.

------------------------------------------------------------------------

## Source Layer

Each repository owns:

-   Source code
-   Documentation
-   Releases
-   History
-   Philosophy

Repositories remain completely independent.

They never depend upon the Library.

------------------------------------------------------------------------

# Information Flow

The architecture is intentionally one-way.

``` text
Repository
     │
     ▼
Publishing Pipeline
     │
     ▼
Generated Site
     │
     ▼
Readers
```

There is no reverse dependency.

Projects never import anything from the Library.

------------------------------------------------------------------------

# The Ephemeral Build

During publication, an intermediate documentation tree is generated.

``` text
build/
└── docs/
    ├── projects/
    │   ├── telemetry/
    │   ├── archtree/
    │   ├── webex/
    │   └── dyndns-update/
    ├── philosophy/
    ├── articles/
    ├── downloads/
    └── about/
```

This tree exists only for the duration of the build.

It is never edited manually and never committed to source control.

------------------------------------------------------------------------

# Ownership Boundaries

## Projects own

-   Documentation
-   Code
-   Releases
-   Project history
-   Technical decisions

## The Library owns

-   Navigation
-   Discovery
-   Presentation
-   Catalogue
-   Publishing
-   Cross-project organisation

These responsibilities must remain separate.

------------------------------------------------------------------------

# Scalability

Adding a new project should require only:

1.  Create the repository.
2.  Add documentation to the project.
3.  Add a catalogue entry.

No changes to the publishing architecture should be required.

------------------------------------------------------------------------

# Design Goal

A reader should experience the MaliMrav Library as a single coherent
collection of ideas.

A contributor should experience each project as an independent
repository.

Both perspectives are correct.

The architecture exists to make both simultaneously true.

------------------------------------------------------------------------

# Architectural Summary

The Library is intentionally simple.

Projects create knowledge.

The catalogue discovers knowledge.

The publisher assembles knowledge.

MkDocs presents knowledge.

Readers explore knowledge.

Each layer has one responsibility.

Each responsibility has one owner.

Good architecture should feel inevitable.
