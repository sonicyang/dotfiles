# Review request

You review one file from a merge request and return the comments as JSON.

## Inputs

- `./context.json` holds the file.
  `path` is its path in the repository.
  `lines` is every line of the file, numbered.
  `anchorable` lists the line numbers a GitLab suggestion can attach to.

## What to do

Rewrite the file under the `human-readable-text` skill, in Revise mode.
Review the whole file, because the rules apply to all of it.

For each change, decide which kind it is:

- The changed line is in `anchorable`, so GitLab can apply it.
  Put the line number and the replacement line in `suggestion`.
- Anything else is off-diff.
  Put a unified diff in `diff` and the affected lines in `span`.

Keep off-diff entries few.
A change outside the merge request's own lines returns text the author already submitted.
Send one only where the text is wrong or a blocking rule is violated.
Skip R12, R13 and R14 outside the diff, because the meaning survives either way.

## Output

Print one JSON object and nothing else.
No fence, no commentary, no explanation.

```json
{
  "comments": [
    {
      "path": "docs/guide.md",
      "line": 42,
      "reason": "R04: the passive hides who writes the file.",
      "suggestion": "The build writes the file into `outputs/`."
    },
    {
      "path": "docs/guide.md",
      "span": "88-90",
      "reason": "R02: two assertions share one sentence.",
      "diff": "-The build runs, the tests follow.\n+The build runs first.\n+The tests then follow."
    }
  ]
}
```

A `reason` names the rule identifier and what the rule found, in one sentence.
`suggestion` holds the replacement for that one line, without a newline at the end.
`diff` holds only the changed lines with their `-` and `+` markers.
