# Information Architecture

> *Helping curious people understand why.*

---

# The Prime Directive

The purpose of the MaliMrav Library is **not** to document projects.

Its purpose is to help curious people understand **why**.

Every architectural decision should be evaluated against that goal.

If a decision improves the organisation of information but makes it harder to understand *why*, it is the wrong decision.

---

# Purpose

The MaliMrav Library is not a collection of copied documentation.

It is a publisher.

Projects remain the authoritative source of their own knowledge.

The Library presents that knowledge as a coherent body of work.

There is always one source of truth.

---

# Core Principles

## One Source of Truth

Every piece of knowledge has exactly one owner.

Documentation is never duplicated.

If information appears in the Library, it originated from the project that owns it.

The Library presents knowledge.

It does not create competing copies.

---

## Separation of Responsibilities

The ecosystem is intentionally divided into three independent responsibilities.

- Projects own knowledge.
- The Publisher transforms knowledge.
- The Library presents knowledge.

Each has a single responsibility.

---

## Architecture Before Implementation

The organisation of knowledge precedes the implementation of tooling.

The publisher implements the architecture.

It does not define it.

---

## Readers Come Before Repositories

Repositories exist to help developers build software.

The Library exists to help readers understand ideas.

Those are different concerns.

The Publisher bridges them.

---

# Architectural Model

The MaliMrav ecosystem consists of three independent actors.

```text
              +-------------------+
              |      Project      |
              +-------------------+
                        │
                        │
                        ▼
              +-------------------+
              |     Publisher     |
              +-------------------+
                        │
                        │
                        ▼
              +-------------------+
              |      Library      |
              +-------------------+
```

## Project

Projects are autonomous.

They own their knowledge.

They evolve independently.

They are responsible for technical correctness and architectural accuracy.

A project never concerns itself with how its documentation will ultimately be presented.

---

## Publisher

The Publisher is the transformation engine.

It never edits documentation.

Its responsibilities are to:

- discover projects
- retrieve project content
- map concepts
- assemble the publication
- generate navigation
- publish the Library

Nothing more.

The Publisher owns no documentation.

---

## Library

The Library is the reader's experience.

Its responsibility is to organise knowledge into a coherent collection.

It provides:

- navigation
- discoverability
- consistency
- cross-project relationships

The Library owns presentation.

It does not own knowledge.

---

# Knowledge and Presentation

Knowledge and presentation are intentionally separated.

Knowledge belongs to projects.

Presentation belongs to the Library.

```text
Knowledge
│
├── Telemetry
│   ├── Overview
│   ├── Architecture
│   ├── Reference
│   └── Roadmap
│
└── archtree
    ├── Overview
    └── Architecture

            │
            ▼

Presentation

Home

Projects

Philosophy

Articles

Downloads

About
```

The Publisher transforms knowledge into presentation without changing the knowledge itself.

---

# Information Hierarchy

The Library is organised around the questions readers naturally ask.

```text
Why am I here?

        ↓

Who is this author?

        ↓

What projects exist?

        ↓

How does this project work?

        ↓

Where can I learn more?

        ↓

Where can I download it?
```

Navigation is therefore a consequence of the reader's journey rather than an arbitrary collection of pages.

```text
Home

↓

Philosophy

↓

Projects

↓

Articles

↓

Downloads

↓

About
```

---

# Project Information Hierarchy

Each project answers a different set of questions.

For example, Telemetry answers:

```text
Why does Telemetry exist?

        ↓

How did it evolve?

        ↓

What is its architecture today?

        ↓

How does it work?

        ↓

Where is it going?
```

Those questions naturally become the project's structure.

```text
Overview

↓

Architecture Journey

↓

Current Architecture

↓

Reference

↓

Roadmap

↓

Changelog
```

Projects remain free to evolve internally, provided they continue to answer those questions.

---

# Knowledge Mapping

The Publisher maps concepts rather than files.

The implementation details of that mapping are intentionally independent of repository structure.

| Project Concept | Library Concept |
|-----------------|-----------------|
| Overview | Overview |
| Architecture Journey | Architecture Journey |
| Current Architecture | Current Architecture |
| Reference | Reference |
| Roadmap | Roadmap |
| Changelog | Changelog |

This conceptual mapping allows projects to evolve their internal file organisation without affecting the reader's experience.

---

# Evolution

The Information Architecture defines enduring principles rather than implementation details.

Repository layouts, publishing pipelines, build tooling, and file names may evolve over time.

The Information Architecture should not.

Its purpose is to ensure that, regardless of how the implementation changes, the reader's journey remains coherent, consistent, and centred on understanding **why**.

---

# Success Criteria

The Information Architecture is successful when:

- Every piece of knowledge has a single authoritative owner.
- Readers never need to know which repository contains a document.
- Projects can evolve independently without requiring changes to the Library.
- The Publisher can be replaced without changing the architecture.
- The Library remains organised around questions rather than repositories.
- Every page helps the reader understand *why*, not merely *what*.
