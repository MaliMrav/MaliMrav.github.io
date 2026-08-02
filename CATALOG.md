# Catalog Specification

> *The contract between Projects and the Publisher.*

---

# Purpose

The Catalog defines how projects become part of the MaliMrav Library.

Rather than maintaining a central database of projects, the Library maintains a lightweight catalogue describing where each project can be found.

Everything else is discovered automatically.

This keeps projects autonomous while allowing the Library to present them as a coherent body of work.

---

# Design Goals

The Catalog exists to achieve four goals.

## Minimal

A project contributes as little metadata as possible.

Everything that can be discovered should be discovered.

---

## Stable

The catalogue should rarely change.

Project documentation may evolve frequently.

Repository layouts may evolve.

The catalogue should not.

---

## Repository Independent

The Publisher should not need to understand a project's internal architecture.

It simply discovers the repository and inspects it.

---

## Single Source of Truth

The catalogue does not duplicate project information.

It points to the authoritative source.

---

# Catalogue Structure

Each project contributes a single manifest.

Example:

```yaml
id: telemetry
repository: MaliMrav/Telemetry
```

Another example:

```yaml
id: archtree
repository: MaliMrav/archtree
```

The manifest intentionally contains only enough information for the Publisher to locate the project.

Everything else is discovered.

---

# Required Fields

## id

A unique identifier within the Library.

The identifier is stable and machine-readable.

Examples:

```text
telemetry
archtree
webex
dyndns-update
```

The identifier is used internally by the Publisher.

It is not intended to be the project's display name.

---

## repository

The canonical Git repository.

Examples:

```text
MaliMrav/Telemetry
MaliMrav/archtree
```

The Publisher uses this to retrieve the project.

---

# Discovery

Once a project has been located, the Publisher discovers its characteristics automatically.

These may include:

- project title
- description
- README
- documentation
- releases
- licence
- changelog
- architecture documents
- reference material
- roadmap

Projects are free to evolve without requiring changes to the catalogue.

---

# Publisher Responsibilities

The Publisher is responsible for validating every catalogue entry.

For each project it must verify:

- the repository exists
- documentation is present
- the project can be published

Errors are reported during the publishing process rather than encoded into the catalogue.

---

# Future Expansion

The catalogue is intentionally minimal.

If future capabilities require additional metadata, new fields may be added without affecting existing projects.

Possible future additions include:

```yaml
branch: main
```

```yaml
visibility: public
```

```yaml
priority: featured
```

```yaml
tags:
  - firmware
  - architecture
  - python
```

These remain optional.

The catalogue should remain discoverable rather than descriptive.

---

# Relationship to the Information Architecture

The Information Architecture defines where knowledge belongs.

The Catalog defines where projects live.

The Publisher connects the two.

```text
Project
      │
      ▼
Catalog Entry
      │
      ▼
Publisher
      │
      ▼
Library
```

---

# Success Criteria

The Catalog is successful when:

- Adding a new project requires only a new manifest.
- Existing projects never need to be modified when the Publisher evolves.
- Projects remain independent.
- Repository structure is discoverable.
- The catalogue contains no duplicated information.