# Information Architecture

> Helping curious people understand why.

## Purpose

The MaliMrav Library brings independent projects together as a coherent body of work. Its purpose is not simply to list repositories or reproduce their documentation. It is to help readers understand what has been built, how the work relates, and why particular decisions were made.

The Information Architecture defines how readers discover that work. It is the model that the Publisher implements; it is not dictated by the current repository layout or by the capabilities of the publishing tools.

## Foundational principles

### One source of truth

Projects remain authoritative for their own code, technical documentation, architecture, roadmap, and releases. The Library presents that material without creating competing copies.

### Projects are independent

Each project can evolve at its own pace and retain its own development workflow. A project should not need to reorganise its repository to fit the Library.

### Readers come before repositories

A repository is organised for the people who develop it. The Library is organised for the people trying to understand it. The Publisher connects those two perspectives.

### Architecture before implementation

The information model is defined first. Catalogue schemas, publishing code, generated navigation, and website structure implement that model; they do not define it.

## The Library model

The Library has several distinct organising concepts. They should complement one another rather than compete for the same job.

### Projects — the work

A project is an independently maintained body of work with its own authoritative repository and documentation.

Project-specific information belongs with that project. The Library should make it easier to discover and understand, not take ownership of it.

### Collections — the shelves

Collections group projects by their primary subject or area of work. They answer:

**What kind of work is this?**

Each project has one primary collection so that the bookshelf remains predictable. Related projects may be cross-linked where useful, but cross-links do not create duplicate project entries.

The initial collections are:

| Collection | What belongs here | Initial project placement |
|---|---|---|
| Embedded & Connected Systems | Embedded hardware and firmware, sensing, wireless communication, connected devices, and observability systems | Telemetry, FieldNode, FieldGateway (planned companion) |
| Developer Tools | Tools that help developers inspect, understand, build, or work with software | archtree, webex |
| Infrastructure & Operations | Practical systems for networking, service operation, deployment, and infrastructure maintenance | dyndns-update |

These are editorial shelves, not rigid technical boundaries. A project's primary placement should reflect the work a reader is most likely to be looking for.

FieldGateway is a planned companion to FieldNode. It belongs in the Embedded & Connected Systems collection, but should not be presented as an established Library project until its repository has been onboarded and contains project information.

The MaliMrav profile repository and the Library publisher repository are ecosystem infrastructure, not entries in these project collections.

### Learning paths — the journeys

A learning path answers a different question:

**Where should I start, and what should I explore next?**

Unlike collections, learning paths may cross several collections and several repositories. They are curated sequences through existing material, not another way of categorising projects.

Potential paths include Explore, Build, Architect, and Engineer. Their actual steps and supporting material will be designed in a later milestone. They are intentionally not part of the initial site navigation.

### Engineering Notes — the connections

Engineering Notes may later provide a place for cross-project explanations, design reflections, and technical articles that help readers connect ideas across the collection.

This section should only be introduced when there is a clear body of material and a defined publishing and ownership model. It is not a placeholder for duplicated project documentation.

## Current site navigation

Milestone 1 establishes a simple, working navigation structure:

- **Home** — introduces the Library and helps readers choose where to begin.
- **Projects**
  - All Projects — explains the collection and links to its shelves.
  - Embedded & Connected Systems.
  - Developer Tools.
  - Infrastructure & Operations.
- **About** — explains the purpose and philosophy behind the Library.

This is the initial public navigation, not a limit on the Library's future development.

The following choices are deliberate:

- Philosophy is part of About and the homepage, rather than a competing top-level destination.
- Downloads belong with the relevant project, where the release and its documentation can be understood together.
- Articles are not exposed as a top-level section until there is a meaningful set of Library material to browse.
- Learning paths are introduced when the catalogue and the underlying project material are ready to support useful journeys.

The intended longer-term navigation may grow to include Learn and Engineering Notes. Those sections should appear only when they contain real, useful content.

## Reader journeys

The initial journey is intentionally straightforward:

1. A reader arrives at Home and understands what the Library is for.
2. The reader opens Projects and chooses a collection.
3. The reader discovers a project and follows through to its authoritative documentation and repository.
4. The reader can explore related work without losing the context of the original project.

As learning paths are added, readers will also be able to start with a goal or level of curiosity and move across projects in a guided sequence.

## Content placement rules

| Information | Primary home |
|---|---|
| Source code, project README, architecture, reference, roadmap, changelog | Project repository |
| Project overview and links to authoritative material | Library project entry |
| Primary subject grouping | Project collection |
| Curated sequence across multiple projects | Learning path |
| Library purpose and author philosophy | About and Home |
| Cross-project editorial material | Future Engineering Notes section |
| Releases and downloadable artefacts | Relevant project entry |

The Library should not create a central Downloads area that separates an artefact from the project it belongs to.

## Relationship to the Publisher

The Publisher implements this architecture.

- The catalogue identifies participating projects and supplies the editorial information needed to place them on the shelves.
- Repository metadata and project documentation remain the sources for project facts and technical content.
- The Publisher discovers and maps that content into the Library's information model.
- The Library presents the resulting collection to readers.

The Publisher must not infer the information architecture from repository directory names or create a different navigation model for each project.

## Success criteria

The Information Architecture is successful when:

- Readers can understand the shape of the Library without knowing its GitHub repository layout.
- Every project has one predictable primary shelf.
- Related projects can be connected without duplicating their entries or documentation.
- Learning paths can cross collections without changing the project taxonomy.
- Project documentation remains authoritative in its own repository.
- Navigation exposes useful destinations rather than empty placeholders.
- The publishing implementation can evolve without changing the reader's conceptual model.

## Milestone 1 scope

This milestone establishes the project collections, the initial site navigation, and the foundational Home, Projects, and About pages.

It does not yet implement catalogue-driven project cards, learning paths, Engineering Notes, or changes to the Publisher pipeline. Those belong to subsequent milestones.
