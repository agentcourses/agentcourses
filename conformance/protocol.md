# Conformance

The conformance suite checks that a runner reads courses the way the [specification](../spec/specification.md) says. It covers reading: lesson order, lesson ids, phases and closings, teaching guidance, homework, preferences, check defaults, evidence kinds, project options and quizzes. It also checks that a runner refuses invalid courses. Teaching behaviour, such as waiting at gates or never deciding a call, cannot be tested this way. The [runner checklist](runner-checklist.md) covers those duties.

## Run the suite

Give the suite an *adapter*: a command that reads one course folder and prints JSON. The suite runs `<adapter> <course-folder>` once for every case.

```bash
agentcourses conformance --adapter "my-runner describe"
```

The reference reading comes from the `agentcourses` command itself:

```bash
agentcourses conformance --adapter "agentcourses describe"
```

## What the adapter prints

For a valid course, the adapter prints the runner's reading. Lessons appear in teaching order. Absent optional check values are `null`. Section flags are `false` when the section is absent or unrecognised in the course's declared version. An empty preference map is `{}`.

```json
{
  "valid": true,
  "name": "build-an-agent",
  "spec": "1.0.0-rc.1",
  "project": ["own"],
  "teaching": true,
  "phases": [{ "title": "Basics", "lessons": ["meet-the-agent", "add-a-tool"], "closing": true }],
  "lessons": [
    {
      "id": "add-a-tool",
      "title": "Add a tool",
      "stage": "build",
      "checks": [
        {
          "id": "tool-registered",
          "kind": "command",
          "run": "python \"$AGENT_LESSON_DIR/checks/tool_registered.py\"",
          "scope": null,
          "required": true,
          "timeout": 30,
          "network": false
        }
      ],
      "calls": ["choose-pace"],
      "preferences": { "choose-pace": "pace" },
      "homework": true,
      "objectives": [{ "id": "agent-has-tool", "evidence": "checked" }],
      "explain_back": false,
      "quiz": 0
    }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `project` | The project options in order, with `own` when the field is omitted. |
| `teaching` | At course level, whether `## Teaching` is recognised. |
| `phases` | Each phase's title and lesson ids, or `[]` when the course has no phases. |
| `closing` | On each phase, whether a closing is recognised. |
| `checks` | Every check with its defaults filled in. |
| `calls` | The call ids in the lesson. |
| `preferences` | On each lesson, a map from call id to preference for calls that name one. |
| `homework` | On each lesson, whether `## Homework` is recognised. |
| `objectives` | Each objective id with its evidence kind: `checked`, `observed` or `explained`. |
| `explain_back` | Whether the lesson has an `## Explain back` section. |
| `quiz` | The number of quiz questions. |

For a course the runner refuses, the adapter prints `{"valid": false, "errors": ["missing-goal"]}` using the applicable stable rule IDs from the vectors. It can map its own diagnostics to these IDs. The list contains distinct IDs in alphabetical order.

The adapter exits zero after printing a reading, even for an invalid course. A crash or non-zero exit is not a refusal.

## How results are compared

Each case folder holds one course and an `expected.json` file. Every key in `expected.json` must match the adapter's output. Keys the adapter adds are ignored, except inside a listed `preferences` map. That map must match in full, including an empty map. Lists must match in full and in order. Types match exactly: `true` does not match `1`.

Cases numbered from `20` are courses a runner must refuse.

## Runtime traces

Reader conformance says nothing about a live tutoring session. Report reader conformance, teaching loop, command execution, observation and progress export separately. Name the format, runner and host versions, the vectors exercised, and any unsupported capabilities. Passing the vectors does not certify a host, and progress export does not claim cross-runner resume.

```bash
agentcourses conformance --trace-adapter "my-runner simulate"
```

The trace harness calls the adapter with the path to each `input.json`. The input contains a scenario id, initial `setup` and ordered `steps` in a simulated host. Apply the steps to the runner with fake learner consent, commands, project files, model providers and storage; never execute the sample commands or send data. Print `{"events": [...]}` from the observed behaviour and exit zero. The adjacent `expected.json` is the comparison, not adapter input. Extra events, missing events or a change of order fail a vector. Event objects can add fields. The traces focus on observable gates, consent, refusals, scope, edit locks, quiz behaviour, resume and export; the checklist covers remaining duties.

The reference tooling implements the reader only. Use the [showcase](https://agentcourses.io/showcase/) to find runners, and qualify the real host separately before claiming runtime conformance. Use `agentcourses capabilities` for an example of an offline capability declaration. A runner can publish the same shape without implementing a transport handshake.
