# Changelog

The format token, authored course SemVer and tooling package version are independent. See [versioning](spec/specification.md#versioning).

## 1.0.0 RC 1 (candidate)

- The unpublished 0.2 draft is superseded, not released as a third format. Authors can add course-wide teaching guidance, phase closings and lesson homework.
- Calls can name preferences that a runner may remember with the learner's agreement.
- Runner rules cover teaching before quizzes, every quiz question, earlier choices and confirmed preferences.
- The tools read the candidate and legacy 0.1. The candidate uses YAML 1.2 with a JSON-compatible subset. H1 boundaries, numbered quizzes and file-only links are enforced as corrections to the shared reader grammar. The legacy schemas and public vectors remain unchanged.
- The candidate corrects SemVer and enables URI checks. SPDX and BCP 47 remain author recommendations, not registry-dependent validity rules. Git projects use explicit tag refs or full commit IDs.
- Quizzes stay formative and cannot block progress. Progress export is an unverified summary, not cross-runner resume. Homework and quizzes never count as evidence.
- Fixture execution is opt-in for reviewed local courses. Runner checks bind consent and report an unavailable or declined check as not run. Reader parity is not host qualification.
- Format snapshots, stricter reader vectors, runtime traces and offline capability discovery accompany Python package `1.0.0rc1`. The candidate workflow uses TestPyPI; stable tags use PyPI.

## 0.1.0 (beta)

The first public beta of Agent Courses: a simpler format, written as one specification page.

- A course is a folder with `COURSE.md`. Each lesson is a folder with `LESSON.md`, and its id is the folder name.
- Optional phases are `###` headings in the course's lesson list.
- Lessons can declare checks, learner calls, objectives, quizzes and an explain-back judged by a rubric.
- Projects can be the learner's own, a folder in the course, or a pinned Git repository. Lessons can add starter files.
- Runners may keep a small, portable `progress.json` that holds no learner content.
- Only structural problems make a course invalid. Teaching-quality problems are warnings.
- The `agentcourses` command validates, describes and tests courses, and runs the conformance suite.
