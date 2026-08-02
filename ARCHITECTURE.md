# Publisher Architecture

> *How the MaliMrav Library transforms independent projects into a coherent body of knowledge.*

---

# Purpose

The Publisher is responsible for building the MaliMrav Library.

Projects remain completely independent.

The Publisher discovers those projects, organises their documentation according to the Information Architecture, and produces a publishable website.

The Publisher never becomes the owner of project documentation.

Its responsibility is transformation, not authorship.

---

# Responsibilities

The Publisher has five responsibilities.

- Discover participating projects.
- Retrieve project documentation.
- Transform project structure into Library structure.
- Generate a consistent navigation experience.
- Publish the resulting documentation.

Everything else belongs to either the Projects or the Library.

---

# Architectural Principles

## Stateless

The Publisher owns no documentation.

Every build starts from the project repositories.

The output is generated from scratch.

Nothing is edited in place.

---

## Deterministic

Given the same catalogue and the same project revisions, the Publisher must always produce the same Library.

Builds should be reproducible.

---

## Non-Invasive

Projects do not change to satisfy the Publisher.

The Publisher adapts to projects.

The catalogue is the only integration point.

---

## Knowledge Mapping

The Publisher does not copy directory structures.

It maps concepts.

For example:

| Project Concept | Library Concept |
|----------------|-----------------|
| README | Overview |
| ARCHITECTURAL_HISTORY | Architecture Journey |
| ARCHITECTURE | Current Architecture |
| docs/reference | Reference |
| docs/roadmap | Roadmap |
| CHANGELOG | Changelog |

The Library presents knowledge rather than repositories.

---

# High-Level Architecture

```
                  catalog/
                      │
                      ▼
            Project Discovery
                      │
                      ▼
           Repository Retrieval
                      │
                      ▼
            Project Inspection
                      │
                      ▼
             Knowledge Mapping
                      │
                      ▼
        Ephemeral Library Assembly
                      │
                      ▼
          Navigation Generation
                      │
                      ▼
               MkDocs Build
                      │
                      ▼
             GitHub Pages Site
```

The output of one stage becomes the input of the next.

Each stage has a single responsibility.

---

# Build Pipeline

The Publisher operates as a pipeline.

## Stage 1 — Discover Catalogue

Read every project manifest.

Determine which repositories participate in the current build.

Output:

- Project registry

---

## Stage 2 — Retrieve Projects

Obtain the source for every participating repository.

Initially this may use local checkouts.

Later versions may clone repositories automatically.

Output:

- Repository working copies

---

## Stage 3 — Inspect Projects

Discover documentation provided by each project.

Examples include:

- README
- Architecture
- Reference
- Roadmap
- Changelog

The Publisher discovers rather than assumes.

Output:

- Project document model

---

## Stage 4 — Knowledge Mapping

Translate project documentation into Library concepts.

For example:

```
README
        │
        ▼
Overview
```

The mapping is semantic rather than structural.

Output:

- Library document model

---

## Stage 5 — Assemble the Library

Construct a temporary documentation tree representing the complete Library.

This build tree exists only for the duration of the build.

Projects remain untouched.

Output:

- Ephemeral documentation tree

---

## Stage 6 — Generate Navigation

Build the Library navigation automatically.

Navigation is derived from the Information Architecture rather than from repository layouts.

Output:

- mkdocs.yml
- Navigation pages
- Project catalogue

---

## Stage 7 — Publish

Invoke MkDocs to generate the static site.

Deploy the generated site to GitHub Pages.

Output:

- Published Library

---

# Ownership

```
Projects
    │
    │ Own documentation
    ▼

Publisher
    │
    │ Owns transformation
    ▼

Library
    │
    │ Owns presentation
    ▼

Readers
```

Each layer has a single responsibility.

---

# Future Evolution

The Publisher architecture intentionally separates responsibilities into independent stages.

Future enhancements may include:

- incremental builds
- repository caching
- release discovery
- search indexing
- cross-project relationships
- automatic article generation
- downloadable release catalogues

These features extend individual stages without changing the overall architecture.

---

# Success Criteria

The Publisher is successful when:

- Projects remain autonomous.
- Documentation has a single source of truth.
- The Library remains consistent.
- Navigation is generated automatically.
- Adding a new project requires only a catalogue entry.
- Every build can be reproduced from source.

The Publisher exists to make independent projects feel like one coherent Library.
