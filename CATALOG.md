# Catalogue Specification

> The contract between Projects and the Publisher.

## Purpose

The catalogue identifies the projects presented by the MaliMrav Library and supplies the small amount of editorial metadata needed to organise them.

It is not a second project database. The catalogue must not duplicate information that can be discovered from a project's repository.

The distinction is:

- **Repository metadata and project documentation** describe the project.
- **Catalogue metadata** decides how the Library organises and relates that project.

## Design goals

### Minimal

Only information that cannot be reliably discovered from the repository belongs in the catalogue.

### Stable

Project documentation may change frequently. The catalogue should change only when a project's Library placement, lifecycle, or editorial relationships change.

### Independent

Projects do not need to know about the Library's categories or navigation. The catalogue is the integration point.

### Single source of truth

The catalogue points to each project's authoritative repository. It does not copy its README, description, release information, licence, or technical documentation.

## Manifest structure

Each project has one YAML manifest in `catalog/` containing the Library-specific metadata.

Example:

~~~yaml
id: telemetry
repository: MaliMrav/Telemetry
category: embedded-connected-systems
status: active
~~~

A project with an explicit relationship to another project may also declare:

~~~yaml
relationships:
  - fieldnode
~~~

## Required fields

### `id`

A unique, stable, machine-readable identifier within the Library.

The identifier is used for internal references, generated overview page paths, and relationships. It is not the project's display name.

IDs must be lowercase slugs containing letters, numbers, hyphens, or underscores. They cannot contain path separators or traversal components.

Examples:

~~~text
telemetry
fieldnode
fieldgateway
archtree
webex
dyndns-update
~~~

### `repository`

The canonical GitHub repository in `owner/name` form.

Examples:

~~~text
MaliMrav/Telemetry
MaliMrav/FieldNode
~~~

### `category`

The project's primary Library collection. Every catalogue project has exactly one primary category.

The initial supported values are:

| Value | Library collection |
|---|---|
| `embedded-connected-systems` | Embedded & Connected Systems |
| `developer-tools` | Developer Tools |
| `infrastructure-operations` | Infrastructure & Operations |

Categories are editorial placement, not technical tags. A project may relate to work in another category without being duplicated on that shelf.

## Optional fields

### `display_name`

An editorial display-name override for the project listing. When omitted, the Publisher uses the repository's name returned by GitHub.

This field is useful when a planned repository has no README or when its repository name does not reflect the preferred reader-facing form. It should not be used to duplicate a name that the repository already supplies adequately.

### `status`

The project's lifecycle within the Library.

Supported values:

- `active` — an established project that is being developed or maintained. This does not imply production readiness.
- `planned` — an intended project whose repository or implementation may not yet be ready for normal project publication.
- `archived` — a project retained for reference but no longer actively developed.

When omitted, the value defaults to `active`.

A planned entry may point to an empty or incomplete repository. The Publisher presents it as planned and generates an overview placeholder until the source repository publishes a README.

### `relationships`

A list of other catalogue project IDs that have a meaningful, intentional relationship to this project.

For example, FieldNode and FieldGateway are separate projects with complementary responsibilities. Their manifests refer to one another.

Relationships are editorial links, not dependency declarations. They must refer to known catalogue IDs, must not include the project itself, and must not contain duplicates.

Where a relationship should be visible from both projects, declare it in both manifests. No technical dependency should be inferred from a catalogue relationship.

## Discovery

Once a repository has been located, the Publisher discovers project facts from its source.

These include:

- project display name (unless overridden editorially)
- repository description and topics
- repository URL, archive state, and default branch
- the current repository README and its source URL
- selected documentation landing pages and project resources discovered from the repository tree

The Publisher uses GitHub's README and Git tree endpoints. It reads the README and inspects repository paths at build time; it does not clone the repository or commit project documents into the Library.

The documentation discovery rules are intentionally selective:

- `docs/index.md`, `docs/README.md`, top-level Markdown guides under `docs/`, and README files below `docs/`
- README files under `hardware/`
- selected top-level resources such as architectural history, changelog, roadmap, contributing guide, philosophy, licence, security policy, and code of conduct

The repository's default branch is used to create canonical source links. Empty repositories are accepted and expose no additional resources. A truncated Git tree is treated as a discovery error rather than silently presenting an incomplete list.

## Presentation

The Publisher generates one Library overview page per project during the MkDocs build.

The README remains authoritative. The generated page:

- supplies a consistent Library title and lifecycle status
- presents the repository README content
- resolves relative document links to the corresponding GitHub source files
- resolves relative image references to their raw repository assets
- links to selected source documentation and project resources, grouped by purpose
- links to related Library projects and the source repository

The Library presents documentation entry points as links only. It does not mirror or reformat the contents of those source documents.

A repository without a README is still a valid catalogue entry. The generated page explains that the source overview is not yet available rather than inventing project content.

The generated pages exist only in the MkDocs build file collection. They are not maintained as duplicate Markdown files in the Library repository.

## Validation

The catalogue reader validates:

- each manifest is a YAML mapping
- required fields are present and non-empty
- project IDs are valid lowercase slugs
- optional display names, when provided, are non-empty strings
- project IDs are unique
- categories and lifecycle statuses use supported values
- relationships are lists of unique, known project IDs
- a project does not refer to itself

Invalid manifests should produce a clear error naming the manifest and the problem. A partial catalogue must not be returned as though discovery succeeded.

## Current catalogue

The initial Library catalogue contains:

| Project ID | Repository | Collection | Status |
|---|---|---|---|
| `telemetry` | `MaliMrav/Telemetry` | Embedded & Connected Systems | Active |
| `fieldnode` | `MaliMrav/FieldNode` | Embedded & Connected Systems | Active |
| `fieldgateway` | `MaliMrav/fieldgateway` | Embedded & Connected Systems | Planned |
| `archtree` | `MaliMrav/archtree` | Developer Tools | Active |
| `webex` | `MaliMrav/webex` | Developer Tools | Active |
| `dyndns-update` | `MaliMrav/dyndns-update` | Infrastructure & Operations | Active |

The profile README repository and the Library publisher repository are ecosystem infrastructure, not project entries in these collections.

## Deliberately deferred metadata

The catalogue does not include project summaries, project descriptions, learning paths, featured rankings, or free-form tags.

Project summaries and technical narratives belong in repository-owned documentation. Learning paths will be introduced when their structure and content are designed. Featured placement should be added only when the Library has a real editorial need for it.

## Relationship to the Information Architecture

The Information Architecture defines the shelves and the reader's experience.

The catalogue records each project's primary shelf and its meaningful relationships.

The Publisher reads the catalogue, discovers repository-owned knowledge, and generates the Library presentation.

~~~text
Project repository ── owns project knowledge and README
        │
        ▼
Catalogue manifest ── records Library placement
        │
        ▼
Publisher ─────────── discovers, maps, and assembles
        │
        ▼
MaliMrav Library ──── presents generated overviews
~~~

## Success criteria

The catalogue is successful when:

- every included project has one stable ID and one primary collection
- the Library can establish project relationships without copying project content
- planned work is distinguishable from established projects
- repository-owned descriptions and documentation are not duplicated in the catalogue
- project overviews follow the current source README
- adding a project requires a manifest and no hand-maintained project overview file
- invalid or inconsistent metadata is reported clearly
