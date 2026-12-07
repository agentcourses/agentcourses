# Security policy

Report suspected vulnerabilities through [GitHub's private security reporting](https://github.com/agentcourses/agentcourses/security/advisories/new). Do not file a public issue with exploit details, secrets or learner data. Include affected versions, the impact and the smallest safe reproduction. If private reporting is unavailable, contact a repository maintainer privately using the contacts in [MAINTAINERS.md](MAINTAINERS.md).

Maintainers aim to acknowledge reports within seven days and agree disclosure timing with the reporter. The latest stable tooling release and current candidate are eligible for fixes. Historical format snapshots stay available for reference; a correction gets a new release and an erratum rather than rewriting old artefacts.

## Running fixtures in CI

Validation and default `agentcourses test` do not execute course commands. For third-party content or an unreviewed pull request, keep that default. Inspect the whole course, including its scripts, fixtures and symlinks, before trusting it.

`agentcourses test --trust-course` is for trusted local content only. It runs commands in a temporary copy of each fixture, with the caller's environment and permissions. It is not a sandbox, does not block network access, and does not isolate the source or terminate an entire process tree.

For reviewed courses in CI, prepare a disposable container or VM with the tools and dependencies installed in advance. Run without network access, secrets, host sockets or privileged mode. Mount reviewed course content read-only. Give an unprivileged user only disposable scratch space, and set process, memory and job time limits. Discard the environment when the job exits. Do not give a trusted execution job write access to the repository or a publishing identity.
