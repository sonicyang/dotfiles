---
name: cxx
description: >
  C++ coding style guide. C++17 without compiler extensions, explicit std:: qualifiers,
  fixed-width <cstdint> types, const auto variables, RAII resources, Rule of Zero/Five,
  exceptions for error paths, references over pointers, #pragma once, GoogleTest + gMock.
  Use when operating on C++ code.
---

# C++ coding styles

## When to use
 - When operating on C++ code

## Language standard

 - Code with C++17 standard without using any compiler extensions.

## Namespaces

 - Never write `using namespace` anywhere — not in headers, not in source files.
 - `using` declarations (e.g., `using std::vector;`) are acceptable inside local function scope only.
 - Always write `std::` explicitly when accessing standard library types and functions (e.g., `std::size_t`, `std::move`, `std::cout`).

## Types

 - Always use `<cstdint>` fixed-width integer types: `std::int32_t`, `std::uint64_t`, etc. Never use plain `int`, `long`, `unsigned`, etc. unless required by an API boundary.

## Variables and const-correctness
 - All variables, except typical function parameters, should use `const auto` instead of explicitly naming the type.
   - Always write `const auto` explicitly, even when it can be inferred.
   - To write a variable with explicit type, write it as `const auto var_name = int{13}`.
   - Use plain `auto` (without `const`) only when the variable must be mutated.

## Resources

 - Manage all resources using RAII.
 - Use STL library whenever feasible.

## Special member functions (Rule of Zero / Rule of Five)

 - Prefer the **Rule of Zero**: compose classes from RAII members (`std::unique_ptr`, `std::vector`, etc.) and declare none of the five special member functions. The compiler generates correct semantics automatically.
 - Apply the **Rule of Five** only when writing a low-level resource manager (e.g., OS handle wrapper, custom allocator): if any one of destructor, copy constructor, copy assignment, move constructor, or move assignment is defined, all five must be defined explicitly.
 - Never define a subset of the five — doing so silently breaks copy or move semantics.

## Error handling

 - Use exceptions for error paths unless explicitly instructed otherwise.

## Pointers and references

 - Prefer references over pointers. Use pointers only when the value may be `nullptr`.
 - Always use `nullptr`. Never use `NULL` or `0` to represent null pointers.
 - Never use mutable output parameters passed by reference. Follow the Google C++ style guide:
   - Output values must be returned by value (including via `std::tuple` or `std::pair` for multiple returns).
   - Pointer parameters signal optional or nullable outputs when unavoidable.
   - `const` references are fine for input parameters.

## Headers

 - Always use `#pragma once` as the include guard. Never use `#ifndef`/`#define`/`#endif` guards.

## Test frameworks

- **Default**: GoogleTest + gMock; prefers gMock-style assertions (`EXPECT_THAT` with matchers)
- **LLVM codebases**: LLVM test framework (lit, FileCheck, llvm::unittest) — never mix the two
