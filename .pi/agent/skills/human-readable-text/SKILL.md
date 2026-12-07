---
name: human-readable-text
description: Use when writing, revising or reviewing documentation, code comments or commit messages.
---

# Human-Readable Text

## Modes

Pick one mode before you write anything.
Compose writes new text from a purpose and a reader.
Revise rewrites existing text and keeps every fact of it.
Review reports violations, quotes the rule identifier for each, and scores the text.

Review changes nothing.
Compose and Revise obey every rule below.

## Invariants

I01 Keep every fact, path, identifier, number and code span of the input.
I02 Add no claim that the input does not support.
I03 Name the reader and the purpose before the first sentence.
I04 Let R01 decide when two rules conflict.

## Scope

These rules govern prose.
A table, a fenced code block and an inline command sit outside every rule.
The Blocked words table below overrides this exemption for a table cell that spells out a sentence.
A rule marked preference corrects a habit, and its violation does not block acceptance.
The gate is the person who owns the text.

## Rules

**R01 Name what the reader would otherwise infer.**
State the actor, the object and the condition of each claim.
A reader who infers any of the three supplies a claim the author never made.
Prefer the name over the reference and the stated condition over the implied one.

**R02 Put one assertion in each sentence.**
A sentence carries one main subject and at most three verb forms.
An auxiliary, a participle and a gerund each count as one verb form.
The verb budget covers every clause of the sentence.
The subject count covers the main clause alone.
Items that "and" joins form one subject or one object.
Two verb forms that share one main subject carry one assertion, with one object or two.
A transitive verb takes its object inside the same sentence.
An intransitive verb and a copula need no object.
Split the sentence when the main clause gains a second subject or the fourth verb form appears.

**R03 Write no semicolon.**
A semicolon marks two assertions that share one sentence.
Split the assertions into two sentences instead.

**R04 Write no passive voice.**
The grammatical subject performs the action of the verb.
Find the actor before you write the sentence.
Recover the actor from the surrounding text when that text names it.
State an absence as an absence, as in "no check reads the file".
Restructure the claim when the actor carries no information.
Apply R16 when the choice changes what the text asserts.
Never supply an actor to satisfy the grammar.
A passive may stand inside an adjective clause, provided its actor carries no information.

**R05 Use at most one relative clause in each sentence.**
A second relative clause belongs in a sentence of its own.

**R06 Keep the relative pronoun in every relative clause.**
Write "the file that the build reads", never "the file the build reads".
A participle is an adjective and not a relative clause, which places it outside R06.
R02 still counts a participle as one verb form.

**R07 Put one sentence on one line.**
End the line at the full stop and start the next sentence on the next line.

**R08 Refer only to the subject or the object of the previous sentence.**
A pronoun that names the subject or the object of the previous sentence is correct.
A demonstrative obeys the same limit as a pronoun.
Repeat the noun when a second noun competes for the reference.
Repeat the noun when an adjective or a verb phrase leaves the reference doubtful.
Name both nouns again when the reference cannot survive this test.

**R09 Write in the present tense.**
Use the past tense for a single past event, such as one completed measurement.
Use the imperative for a step that the reader performs.
Use no future tense for a step that follows from the previous one.

**R10 Keep each sentence at twenty words or fewer.**
Count code, paths and identifiers as one word each.
A claim that needs six words takes six words.

**R11 State the relation between two sentences with a connective.**
Add "also" or "either" to a second statement of the same shape.
Add "first", "then", "after that" or "finally" to mark a sequence.
Add "therefore" or "because" to mark a cause.
Add "however" or "but" to mark a contrast.
A chain without a connective asserts no relation.
An explicit connective keeps the reader from supplying the relation.
Write "also" only where the previous sentence names the first of the two acts.
An "also" without a named partner sends the reader looking for a relation the text leaves out.

**R12 (preference) Name the set once when a claim holds of every member.**
Write "The experiments time their scenarios twice", not a third "Each experiment".
Keep the distributive subject where one member differs from the others.

**R13 (preference) Use the established noun of the domain where one exists.**
Write "collection overhead", not "the cost that the collection adds".
The noun also spends fewer verb forms, which serves R02.

**R14 (preference) Prefer the plain word to the ceremonial one.**
Write "use", not "utilize", and write "start", not "commence".
A ceremonial word costs the reader a translation and buys no precision.

**R15 Name a linked section by that section's own heading.**
Write "as the prerequisites in [examples/README.md](…/#prerequisites) describe".
A name that differs from the heading makes the reader check whether the link lands where it claims.

**R16 Escalate an ambiguity that changes the claim.**
A sentence is ambiguous when its words support two readings that assert different things.
Write the reading that the evidence favours, and record both readings with that evidence.
When the evidence favours neither reading, ask the gate before you write the sentence.
A difference of wording alone is not an ambiguity.
Decide it and move on.
The gate's answer becomes a rule, which keeps the same question from returning.

**R17 (review mode) Score the text on readability and reasonableness, then report the weaker score.**
Readability starts at ten and loses one point for each blocking violation.
Readability also loses half a point for each preference violation.
Reasonableness starts at ten and loses two points for each fault.
Count four faults: an unsupported claim, a contradiction with the input, a reference with no antecedent, and unrelated neighbours.
The report quotes the sentence behind every deduction.
Neither score falls below zero.
Report the weaker score, because rules alone cannot tell readable nonsense from a good text.

## Blocked words

A word in this table has no form the rules accept.
A blocked word never survives a revision.
The replacement carries the same claim, which leaves no fact changed.
A row that offers several words takes the one that the sentence means.

| Write                                 | Never write |
| ------------------------------------- | ----------- |
| judgment                              | verdict     |
| hotspot, bottleneck, prioritised item | lever       |

## Procedure

1. State the reader and the purpose in one line, then keep that line out of the text.
2. Fix the assertions of the input, one assertion per sentence and one sentence per line.
3. Name the actor of every verb.
4. Repeat a noun instead of reaching for a reference.
5. State the relation between neighbouring sentences.
6. Sweep the text for R03, R05, R06, R09 and R10.
7. Report each unresolved actor and each ambiguity, with the claim, both readings and the evidence.

## Self-check

Answer these before you deliver the text.

1. Does every verb have a named actor?
2. Does every sentence carry one assertion?
3. Does any sentence need its predecessor to be understood?
4. Does any reference have two possible antecedents?
5. Does any sentence pass twenty words?
6. Does any semicolon, passive or naked relative clause remain?
7. Does the text keep every fact of the input?
8. Does every sentence sit on its own line?
9. Do two neighbouring sentences state their relation?
10. Does any sentence carry two readings that assert different things?

## Surfaces

Documentation and comments obey every rule.
A commit message obeys R02, R04, R09 and R11 in its subject line.
The subject line carries the imperative mood.
Surfaces beyond these wait for the gate to specify them.
