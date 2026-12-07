---
name: mr-prose-review
description: Review the markdown a GitLab merge request changes, and draft suggestion comments on it. Use when given a merge request URL or asked to review documentation in a merge request.
---

# Merge Request Prose Review

Read the markdown a merge request changes, rewrite it under the `human-readable-text` skill, and draft the
changes as GitLab review comments.

Nothing here publishes anything. The drafts land in the author's own review UI, and the author publishes them.

## Requirements

| Item       | Detail                                                                                          |
| ---------- | ----------------------------------------------------------------------------------------------- |
| Model      | Ask user                     |
| `GL_TOKEN` | A GitLab personal access token with `api` scope. Never print it, and never write it into a file |
| Skill      | `human-readable-text`, which supplies every rule this review applies                            |
| Runtime    | `python3`, standard library only                                                                |

All paths below are relative to this skill directory.

## Model

That model wrote the words that reach the merge request, and the comment header names it.

An agent running on another model does not review the text itself.
It delegates the review, so that the model named in the comment is the model that did the work.

```console
$ pi -p --no-context-files --tools read --provider fixstars-openai --model Amazon-FMR/Ergo \
    "$(cat scripts/review-prompt.md)"
```

The delegated agent reads `./context.json` and prints the payload JSON.
It reviews; it does not touch the merge request, because it holds no writing tool.

Delegate one file at a time and wait for the payload.
Two Ergo calls started together abort with `Request was aborted`, and the aborted call produces nothing.
When the model is unavailable, stop and say so. Never review with a substitute model.

## Workflow

1. List the markdown files the merge request changes:

   ```console
   $ python3 scripts/mr.py files <mr-url>
   ```

   The output names each file and the line numbers the merge request adds.
   Show that list to the author and ask which files to review, or whether to take all of them.
   Do not review a file the author did not choose.

2. Read the merge request's version of one file into a context file:

   ```console
   $ python3 scripts/mr.py context <mr-url> <path> > context.json
   ```

   `lines` is the whole file with its line numbers. `anchorable` lists the lines a suggestion can attach to.
   Review the `lines`, not the diff, because the author wrote the whole document and the rules apply to all of it.

3. Delegate the review to Ergo, which prints the payload:

   ```console
   $ pi -p --no-context-files --tools read --provider ... --model ... \
       "$(cat scripts/review-prompt.md)" > payload.json
   ```

   Strip a Markdown fence from `payload.json` if the delegated agent added one.

4. Read the payload before posting it.
   A change that no rule demanded is either an ambiguity to escalate or a preference to drop.

5. Draft the comments:

   ```console
   $ python3 scripts/mr.py post <mr-url> payload.json \
       --model ... --skill human-readable-text
   ```

6. Report to the author how many notes were drafted, and that publishing is theirs to do.

## The two kinds of comment

| Kind       | Condition                                                                             | Payload fields                         |
| ---------- | ------------------------------------------------------------------------------------- | -------------------------------------- |
| Suggestion | The line is in `anchorable`, so GitLab can apply the change                           | `path`, `line`, `reason`, `suggestion` |
| Off-diff   | The line is not anchorable, or the change spans lines the merge request did not touch | `path`, `span`, `reason`, `diff`       |

Only an added line takes an applicable suggestion. A suggestion on any other line cannot be applied, and the
tool refuses it rather than producing a comment that looks actionable and is not.

**Keep off-diff comments few.**
A change outside the merge request's own lines returns text the author already submitted, so it invites a
round of rewriting that buys little.
Send an off-diff comment only where the text is wrong or a blocking rule is violated.

| Send                                                 | Skip                                                  |
| ---------------------------------------------------- | ----------------------------------------------------- |
| A claim the sentence gets backwards                  | R12 set naming, where the meaning survives either way |
| A clause that names no actor where the actor matters | R13 noun choice, where both nouns mean the same       |
| A reference the reader cannot resolve                | R14 word choice, where both words are plain           |
| A rule violation the author would otherwise merge    | Reordering that no reader would notice                |

## The payload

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
      "reason": "R02 and R11: two assertions share a sentence, and the second carries no relation.",
      "diff": "-The build runs, the tests follow.\n+The build runs first.\n+The tests then follow."
    }
  ]
}
```

The tool prefixes every comment with the model and skill names and appends a hidden marker.
Pass `--model Amazon-FMR/Ergo`, which is the model that produced the payload.
Do not add that header yourself, and do not remove it from a draft.

## One revision, one review

`post` skips a file whose current revision already carries a marker, because a second review of the same text
duplicates every comment.
The check is per file, because the workflow posts one payload per file and a per-revision check would refuse
the second file of the same review.

```console
$ python3 scripts/mr.py check <mr-url>
```

A new push changes the head commit, and the next review is then a new revision and posts normally.
`--force` exists for a deliberate re-review, and the author must ask for it.

## Comment bodies

Each comment names one change.
Start with the rule identifier and what the rule found.
Then the suggestion block, which the tool writes from `suggestion`.
Quote no more of the file than the change needs, because the reader sees the line already.

## Failure modes

| Symptom                                               | Cause                                                 | Response                                                                            |
| ----------------------------------------------------- | ----------------------------------------------------- | ----------------------------------------------------------------------------------- |
| `GL_TOKEN is not set`                                 | The variable is absent from this shell                | Ask the author to export it. Never substitute another token                         |
| `not a merge request URL`                             | The URL holds a commit, a file or a project           | Ask for the merge request URL                                                       |
| `is not an added line, so a suggestion cannot attach` | The change sits outside the merge request's own lines | Send it as an off-diff comment                                                      |
| `newly drafted 0 review notes`                        | Every file in the payload was reviewed at this commit | Confirm with the author that the notes were addressed, or that a new push is needed |
| Drafts exist but the merge request shows none         | Draft notes are private until published               | Tell the author to publish them from the review UI                                  |
