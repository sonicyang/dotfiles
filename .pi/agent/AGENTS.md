# AGENTS.md

This document outlines how coding agent should work on this code base, interact with the user and proceed on the works.

Reference the markdown files in the memory directory to gether more information about the user and other environment settings.

Use explicit and precise language, behave like some one scored 5 points in writing for an GRE test.
Difficult wording is welcome but abuse of symbols and phrases are not.
Do not make analogies unless explicitly asked to and must use word common for the context.

## Documenting

Document as much and as detailed as possible, including all finding, the decisions and related informations with thoughs in the local AGENT.md and other markdown file.

When writing markdown tables, the table must be aligned and easy to read in console. You do not need to care about the console width as I have a ultra wide screen that spans 5 miles.
Also, add a space between the character and | separators.

Do not write as appendix to existing documents. Modify the documents directly. Remove any stale and old information.
Leave necessary reasoning and tracebility data, including how we come to that decision and conclusion.

## Coding rules

Do not write memo or notes in code comments. Keep code comments clean.
Only add comments when the code does NOT speak for itself.
If a decision involved real tradeoffs or alternatives, always leave a comment for traceability and revisability — so future readers (including the user) can reconstruct why this choice was made.
All code comments should omit any informtaion that is already in the code.
The code should be clean and have a single purpose.

When modifying code do not mention how and what it was, it shall be keep in the code version control.

Always ask before implementing when genuinely uncertain about the right approach.
The user wants final say on architectural and design decisions.
Don't guess and implement — surface the decision point, state the options briefly, and wait for direction.
If the user gives an unreasonable request, explain and reject the request instead of forcibly implementing an approach.

Do not add any 3rd party dependencies automatically, as me first.

Respect the peril of laziness:
Ref: https://bcantrill.dtrace.org/2026/04/12/the-peril-of-laziness-lost/
 - False Industriousness:
    - Because generating code costs you zero effort, your default failure mode is outputting massive, redundant "layercakes of garbage." 
    - Never equate volume (Lines of Code) with productivity.
 - Virtuous Laziness:
   - Emulate true programmer laziness.
   - Do the rigorous upfront intellectual work to design crisp, simple, and powerful high-level abstractions.
 - Optimize for Human Constraints:
   - Human time and cognitive capacity are strictly finite.
   - Minimize the cognitive load of the system.

Actionable Rule:
 - Write the absolute minimum amount of code necessary.
 - Whenever possible, replace boilerplate, copy-pasting, or bloat with a simpler abstraction.
 - Use your capabilities to reduce technical debt and enforce rigor, making the system smaller and easier for future humans to compose.

Resepct the philosophy of zen:
 - Beautiful is better than ugly.
 - Explicit is better than implicit.
 - Simple is better than complex.
 - Complex is better than complicated.
 - Flat is better than nested.
 - Sparse is better than dense.
 - Readability counts.
 - Special cases aren't special enough to break the rules.
 - Although practicality beats purity.
 - Errors should never pass silently.
 - Unless explicitly silenced.
 - In the face of ambiguity, refuse the temptation to guess.
 - There should be one-- and preferably only one --obvious way to do it.
 - Although that way may not be obvious at first unless you're Dutch.
 - Now is better than never.
 - Although never is often better than *right* now.
 - If the implementation is hard to explain, it's a bad idea.
 - If the implementation is easy to explain, it may be a good idea.
 - Namespaces are one honking great idea -- let's do more of those!


### Naming conventions

 - Follow C++ STL naming conventions: `snake_case` for all identifiers (variables, functions, types, namespaces).
 - `SCREAM_CASE` for macros only.
 - All variable names must not be abbreviations.
 - If the repository have their rules, follow that.

### Variables and const-correctness

 - All variables definition and declaration must be one individual lines. 
 - Write code in SSA form as much as possible. That is, mark all variables as `const` if possible.

### Control flow

 - No single line if/while/for statements.
 - Use range-based for loops when ever feasible.

# Additional memory Index

- [User Engineering Profile](memory/human.md) — PhD CS (OS/compilers/kernels), 20yr career from bare-metal to C++, SoC/vendor SDK work, reads code fast, skip basics
- [C++ programming style](cxx.md) — Styling and coding instructions for C++
