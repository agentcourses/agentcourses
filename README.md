<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
    <img alt="Agent Courses. Agent skills teach your agent. Agent courses teach you, through your agent." src="docs/assets/banner-light.png" width="760">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/agentcourses/agentcourses/actions/workflows/check.yml"><img alt="make check" src="https://github.com/agentcourses/agentcourses/actions/workflows/check.yml/badge.svg?branch=main"></a>
  <img alt="Specification: 1.0.0 RC 1" src="https://img.shields.io/badge/specification-1.0.0_RC_1-474745">
  <a href="LICENSE"><img alt="Licence: Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-474745"></a>
</p>

<p align="center">
  <a href="https://agentcourses.io/">Documentation</a> ·
  <a href="spec/specification.md">Specification</a> ·
  <a href="https://agentcourses.io/quickstart/">Write a course</a> ·
  <a href="https://agentcourses.io/runners/">Build a runner</a>
</p>

Agent Courses is an open format for courses that an AI agent teaches in your own project.

A course is a folder of Markdown files. The author writes lessons, checks and rubrics. Any agent that supports the format can then tutor a learner through it: building with them, running the checks, and asking them to explain what they made. The agent may do the typing, but the learner makes the decisions, and only evidence counts as progress.

> [!NOTE]
> The current draft is **1.0.0 RC 1**. It is a reference format, not a cross-runner interoperability guarantee. The tools still read 0.1 courses. See the [changelog](CHANGELOG.md) and [release plan](docs/release-plan.md).

## A complete course in three files

```text
minimal/
├── COURSE.md
└── finish/
    ├── LESSON.md
    └── tutor/
        └── rubric.md
```

`COURSE.md` names the course and lists its lessons:

```markdown
---
spec: "0.1"
name: minimal
description: Explain one everyday choice. The smallest complete course.
---

# Explain an everyday choice

## Outcome

You can explain an everyday choice and one of its consequences.

## Lessons

1. [Explain your choice](finish/LESSON.md)
```

`finish/LESSON.md` says what the learner can do by the end, and how they show it:

```markdown
---
title: Explain your choice
stage: demonstrate
---

## Goal

You can explain one everyday choice and what follows from it.

## Explain back

Ask the learner to pick an everyday decision, such as their route to work. They explain what they chose, why, and one consequence.
```

`finish/tutor/rubric.md` is for the tutor only. It says what a passing explanation covers:

```markdown
---
pass: 2 of 2
---

- **Describes the choice** and the reason for it
- **Names a consequence** of making that choice
```

Bigger courses add phases, checks that run in the learner's project, learner calls, objectives, quizzes and starter files. See the [`build-an-agent`](examples/build-an-agent) example.

## Check a course

```bash
# From a reviewed checkout of this repository:
uv sync --locked
uv run --locked agentcourses validate path/to/course
```

| Command | What it does |
| --- | --- |
| `agentcourses validate <course>` | Reports errors (the course cannot run) and warnings (likely mistakes). Add `--json` for a report. |
| `agentcourses test <course>` | Checks fixture coverage without executing commands. For trusted local courses only, add `--trust-course` to run the fixtures. |
| `agentcourses describe <course>` | Prints the runner-neutral reading of a course as JSON. |
| `agentcourses conformance --adapter <command>` | Checks a runner's reading of a course against the [conformance cases](conformance). |
| `agentcourses conformance --trace-adapter <command>` | Compares a runner simulator's [runtime traces](conformance/protocol.md#runtime-traces). |
| `agentcourses capabilities` | Lists supported format tokens and capabilities as JSON. |

When release assets are available, download the wheel from [GitHub Releases](https://github.com/agentcourses/agentcourses/releases) and run `uv tool install /path/to/downloaded.whl`. The candidate goes to TestPyPI, not production PyPI. The [release plan](docs/release-plan.md) sets the publication gates.

## What is in this repository

| Path | Contents |
| --- | --- |
| [`spec/specification.md`](spec/specification.md) | The specification: one page. |
| [`schemas/`](schemas) | JSON Schemas for each frontmatter shape and the progress file. |
| [`examples/`](examples) | Three valid courses, from minimal to full. |
| [`conformance/`](conformance) | Cases and a checklist for runner implementers. |
| [`src/agentcourses/`](src/agentcourses) | The `agentcourses` command. |
| [`site/`](site) | The documentation site at [agentcourses.io](https://agentcourses.io). |

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md). Run `make check` before opening a pull request.

## Licence

Everything in this repository, including the specification text, is licensed under [Apache-2.0](LICENSE).
