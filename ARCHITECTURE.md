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
- Retrieve repository metadata and, in a later stage, project documentation.
- Transform project information into Library structure.
- Generate a consistent reader-facing experience.
- Prepare the site for publication.

Everything else belongs to either the Projects or the Library.

---

# Architectural Principles

## Stateless

The Publisher owns no project documentation.

Catalogue metadata and repository metadata are read at build time. The generated Library is presentation output, not a second source of truth.

## Deterministic

Given the same catalogue and the same repository metadata, the Publisher must produce the same Library presentation.

Collection ordering is explicit and stable.

## Non-Invasive

Projects do not change to satisfy the Publisher.

The Publisher adapts to projects.

The catalogue is the editorial integration point.

## Knowledge Mapping

The Publisher does not copy directory structures.

It maps concepts.

For example:

| Project Concept | Library Concept |
|----------------|-----------------|
| GitHub repository name | Project display name |
| GitHub repository description | Project summary |
| Catalogue category | Primary collection |
| Catalogue status | Lifecycle status |
| Catalogue relationships | Related projects |

Project README, architecture, reference, roadmap, and changelog material remain in their source repositories. Importing and mapping those documents is a later Publisher capability.

---

# High-Level Architecture

```
                  catalog/
                      │
                      ▼
            Project Discovery
                      │
                      ▼
          GitHub Metadata Lookup
                      │
                      ▼
            Library Assembly
                      │
                      ▼
          Collection Presentation
                      │
                      ▼
             MkDocs Build Hook
                      │
                      ▼
               MkDocs Build
                      │
                      ▼
             GitHub Pages Site
```

The current presentation path discovers repository metadata and inserts catalogue-driven project listings into the collection pages during the MkDocs build.

It does not clone repositories or copy their README and documentation.

---

# Build Pipeline

## Stage 1 — Discover Catalogue

Read every project manifest and validate the Library metadata.

Output:

- Project registry
- Project placement and relationships

## Stage 2 — Discover Repository Metadata

For each catalogue project, query the public GitHub repository API.

The current implementation reads:

- repository name
- repository description
- canonical repository URL
- topics
- archived state
- repository size (used to identify an empty repository)

A `GITHUB_TOKEN` environment variable may be supplied to authenticate API requests and increase the available rate limit. Public repositories can otherwise be read without authentication.

Output:

- Repository metadata for each project

This stage does not clone source repositories.

## Stage 3 — Discover Project Knowledge

This is a future stage.

The Publisher will inspect project repositories and discover their README, architecture, reference, roadmap, changelog, licence, and release information.

Output:

- Project document model

## Stage 4 — Knowledge Mapping

Translate discovered project documentation into Library concepts.

For example:

```
README
        │
        ▼
Project Overview
```

The mapping is semantic rather than structural.

Output:

- Library document model

## Stage 5 — Assemble the Library

Combine the catalogue's editorial metadata with repository-derived project metadata.

Group projects by their primary collection and resolve explicit relationships.

Output:

- Assembled Library model

## Stage 6 — Present and Build

The MkDocs hook obtains the assembled Library before page rendering.

It inserts each project's discovered name, description, status, and repository link into the appropriate collection page. Related projects are linked from their catalogue relationships.

MkDocs then renders the complete static site.

Output:

- Collection pages populated from the catalogue

## Stage 7 — Publish

Deployment is outside the current implementation.

The generated static site can be deployed through the configured GitHub Pages workflow or another publication mechanism.

---

# Ownership

```
Projects
    │
    │ Own source and technical knowledge
    ▼

Publisher
    │
    │ Discovers and transforms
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

- repository caching
- README and documentation discovery
- architecture and reference mapping
- release discovery
- search indexing
- cross-project relationships
- downloadable release catalogues
- automated deployment

These features extend individual stages without changing the overall architecture.

---

# Success Criteria

The Publisher is successful when:

- Projects remain autonomous.
- Documentation has a single source of truth.
- The Library remains consistent.
- Collection placement comes from the catalogue.
- Project facts come from their repositories.
- Adding a project requires a catalogue entry and no hand-edited shelf listing.
- Every build can be reproduced from the same catalogue and repository metadata.

The Publisher exists to make independent projects feel like one coherent Library.
