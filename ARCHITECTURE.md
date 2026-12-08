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
- Retrieve repository metadata and discover source documentation.
- Transform project information into Library structure.
- Generate a consistent reader-facing experience.
- Prepare the site for publication.

Everything else belongs to either the Projects or the Library.

---

# Architectural Principles

## Stateless

The Publisher owns no project documentation.

Catalogue metadata, repository metadata, and the current README are read at build time. The generated Library is presentation output, not a second source of truth.

## Deterministic

Given the same catalogue, repository metadata, and repository README contents, the Publisher must produce the same Library presentation.

Collection ordering is explicit and stable.

## Non-Invasive

Projects do not change to satisfy the Publisher.

The Publisher adapts to projects.

The catalogue is the editorial integration point.

## Knowledge Mapping

The Publisher does not copy directory structures.

It maps concepts.

| Project Concept | Library Concept |
|---|---|
| GitHub repository name | Project display name |
| GitHub repository description | Project summary in collection listings |
| Repository README | Generated project overview |
| Catalogue category | Primary collection |
| Catalogue status | Lifecycle status |
| Catalogue relationships | Related projects |

Project READMEs, architecture, reference, roadmap, and changelog material remain owned by their source repositories. The README is discovered at build time and rendered as the body of a generated Library overview. No project documentation is maintained as a second source file in the Library repository.

---

# High-Level Architecture

~~~
                  catalog/
                      │
                      ▼
            Project Discovery
                      │
                      ▼
       GitHub Metadata and README Lookup
                      │
                      ▼
            Library Assembly
                      │
             ┌────────┴────────┐
             ▼                 ▼
     Collection Listing   Project Overviews
             │                 │
             └────────┬────────┘
                      ▼
             MkDocs Build Hook
                      │
                      ▼
               MkDocs Build
                      │
                      ▼
             GitHub Pages Site
~~~

The Publisher discovers repository metadata and README content, assembles the Library, and supplies collection listings and generated project pages to MkDocs.

It does not clone repositories or commit copies of their README files.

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
- repository size

A `GITHUB_TOKEN` environment variable may be supplied to authenticate API requests and increase the available rate limit. Public repositories can otherwise be read without authentication.

Output:

- Repository metadata for each project

This stage does not clone source repositories.

## Stage 3 — Discover Project Documentation

For each catalogue project, query GitHub's repository README endpoint.

The Publisher retrieves:

- README path
- canonical GitHub URL for the source README
- current Markdown content

A repository without a README is represented explicitly as having no README. This is valid for an empty or planned project such as FieldGateway; it does not cause project discovery to fail.

Output:

- Repository-owned README content, or an explicit absence

## Stage 4 — Knowledge Mapping

Map the source README to a reader-facing Library overview.

The generated page:

- uses the Library's display name and lifecycle status
- includes a direct link to the repository and source README
- presents the source README without maintaining a duplicate copy
- resolves README-relative document links to their GitHub source files
- resolves relative image references to raw repository assets
- links explicit catalogue relationships to other generated project overviews

Unsafe active HTML in the README is removed before presentation. Fenced code examples remain unchanged.

Output:

- Markdown content for each generated project page

## Stage 5 — Assemble the Library

Combine the catalogue's editorial metadata with repository-derived metadata and README content.

Group projects by their primary collection and resolve explicit relationships.

Output:

- Assembled Library model

## Stage 6 — Present and Build

The MkDocs hooks obtain the assembled Library before page rendering.

The `on_files` hook adds one in-memory generated page for every catalogue project. These pages are not stored in the Library source tree.

The `on_page_markdown` hook inserts generated project listings into the All Projects page and the three collection pages.

MkDocs then renders the complete static site.

Output:

- Collection pages populated from the catalogue
- Project overview pages generated from repository-owned READMEs

## Stage 7 — Publish

Deployment is outside the current implementation.

The generated static site can be deployed through the configured GitHub Pages workflow or another publication mechanism.

---

# Ownership

~~~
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
~~~

Each layer has a single responsibility.

---

# Future Evolution

The Publisher architecture intentionally separates responsibilities into independent stages.

Future enhancements may include:

- repository caching
- discovery of additional project documents such as architecture, reference, roadmap, and changelog material
- licence and release discovery
- richer cross-project relationships
- learning paths and engineering notes
- search indexing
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
- Project overviews always derive from the current source README at build time.
- Adding a project requires a catalogue entry and no hand-edited shelf listing or overview page.
- Every build can be reproduced from the same catalogue and repository content.

The Publisher exists to make independent projects feel like one coherent Library.
