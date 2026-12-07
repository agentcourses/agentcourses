# Agent Courses 1.0.0 release plan

The first release candidate is a **reference format**. It sets expectations and provides tests, but does not claim that independent runners or hosts behave identically.

## Release identifiers

| Surface | Candidate | Stable target |
| --- | --- | --- |
| Course format token | `1.0.0-rc.1` | `1.0.0` |
| Python package | `1.0.0rc1` | `1.0.0` |
| Git tag | `v1.0.0-rc.1` | `v1.0.0` |
| Registry | TestPyPI | PyPI |

A course's own SemVer is independent. The unpublished 0.2 draft rolls into the candidate. Existing 0.1 artefacts remain served at their original addresses. Migration from 0.1 is opt-in: update the token, review the tightened grammar, use explicit Git tag refs or commit IDs, and validate and test the course again. Version changes do not import prior progress as verified evidence.

## Before tagging the candidate

1. **Release maintainer:** review and merge only after `make check` and review succeed. Check the examples, the reader's acceptance and refusal vectors, the trace contract and untrusted fixture defaults. Review the spec diff against the 500-line and 60-MUST limits.
2. **Repository admin:** enable [private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/configuring-private-vulnerability-reporting-for-a-repository). Protect `main` and release tags, require checks, and create protected GitHub Actions environments named `testpypi` and `pypi`. Require a human release reviewer and only allow release tags.
3. **Registry owner:** create trusted publishers independently on [TestPyPI](https://test.pypi.org/manage/account/publishing/) and [PyPI](https://pypi.org/manage/account/publishing/). Use project `agentcourses`, owner `agentcourses`, repository `agentcourses`, workflow `release.yml`, and the matching environment. Use Pending Publisher if the project is not yet registered. Verify name ownership and branch permissions before approving the first run. Do not add API tokens.
4. **Release maintainer:** confirm the site serves both versioned sets and the candidate digest matches `spec/releases.json`. Confirm pre-publication docs install from a reviewed checkout and link no uncreated tags. Tag only the reviewed main commit. Do not re-point an existing tag.

## Publish and verify the candidate

The tag workflow checks the tag and package version, builds a wheel and sdist, and installs each across Linux, macOS and Windows on Python 3.11–3.14. Only after the smoke matrix passes does the protected job publish to TestPyPI using OIDC. It then creates a GitHub prerelease with the same wheel and sdist.

The release reviewer independently verifies the two GitHub assets and their checksums against TestPyPI, performs a clean installation from the published wheel, and repeats `--version`, `validate`, `test` without trust, and reader conformance. Probe published spec, schema and vector endpoints, including 0.1. Only after publication, document a pinned registry install and make sure the docs gate confirms that version exists. Do not run untrusted fixtures to verify publication.

If the matrix fails, do not approve publication. Fix the cause and use a new candidate if the tagged artefacts or format bytes change. If the registry succeeded but GitHub Release creation failed, verify the registry hashes and attach the same artefacts through a maintainer-approved recovery. Never overwrite a registry version; yank a broken release and publish a new version.

## Candidate period and Tutr dependencies

Allow at least one week after the candidate's publication for course-author and implementer feedback. The digest can change while the candidate is in review, before its release tag exists. Each subsequent fix that changes an immutable artefact gets a new candidate token, version and tag. Keep earlier candidate snapshots and attach errata instead of editing them in place.

Before the stable interoperability claim, the **Tutr maintainers** should:

- Publish installable `tutr-dev` artefacts and Git tags; exercise the real plugin install. Relax embedding pins as appropriate, settle the open API work and prove adoption in the platform before freezing the SDK.
- Target the exact Agent Courses candidate token. Align YAML, Markdown, Git refs and diagnostics; map rejection IDs in the reader adapter. Remove the wrong-answer quiz lock and do not adopt exported summaries as session evidence.
- Publish the threat model. Use a host-backed approval and edit-lock mechanism rather than a tutor assertion. Qualify the actual ChatGPT, Codex, Claude Code and Pydantic AI hosts with records covering gates, refusals, edit locks, resume and retries; list capabilities the host cannot enforce.
- Build the optional core `tutr mcp` stdio bridge around narrow legal actions and bounded evidence. Use host elicitation where available, disclose providers and never treat authored annotations as authority. Ship host-provider conformance tests. Keep MCP out of the folder grammar.
- Support companion videos in the Tutr extension `metadata.tutr.videos`, not in Agent Courses core.
- Serve versioned Tutr CLI schemas; publish compatibility, storage and deprecation policy. Document any Windows or host limitations rather than claiming unsupported capabilities.

The **Agent Courses maintainers** should obtain a second independent runner and publish a conformance matrix with reader, teaching, execution, observation and export evidence by runner and host. Until that exists, keep the reference-format qualification. No runner can claim portable resume based on `progress.json`.

## Cut stable 1.0.0

Target the next maintainer review after the candidate period, not a fixed date. Resolve release-blocking safety and reader issues, record all errata decisions, review Tutr's qualification evidence and decide whether stable can claim only the reference format. If the format changes incompatibly, run another candidate first. Add a new immutable format entry and retain all older ones, update package metadata and documentation, and repeat the full gate. A stable tag repeats the build and smoke matrix, publishes to PyPI via the protected environment, then creates the GitHub Release with the tested assets.

After publication the owner checks registry installs, hashes, the site archives and stable examples from a clean environment. Enable pinned stable install commands only once they resolve. Announce the version, migration guidance, known limitations and interoperability evidence together.
