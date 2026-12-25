# Empmontag Language Specification — Core 0.1

Status: Draft reference specification  
Language: Empmontag  
Source extension: .emp  
Scope: General-purpose  
Source policy: Controlled by EMP

## 1. Design goals

Empmontag is an independent general-purpose programming language. It is not HTML, a markup language, or a video-only language. Media editing is intended to be provided by libraries in a later milestone.

The initial implementation is a tree-walk reference interpreter. This document defines only the implemented 0.1 core. Future features must be specified before being treated as stable.

## 2. Source text

- Source files are UTF-8 text and use the .emp extension.
- String values support Unicode, including Arabic.
- Identifiers in 0.1 accept Unicode letters, digits after the first character, and underscore.
- Newlines and semicolons separate statements.
- A line comment begins with // and continues to the end of the line.

## 3. Lexical elements

Keywords: let, const, fn, return, if, else, while, true, false, null, and, or, not.

Literals: integers, decimal numbers, single- or double-quoted strings, booleans, and null.

Operators: +, -, *, /, %, ==, !=, <, <=, >, >=, !, and, or, not.

## 4. Declarations and assignment

~~~emp
let score = 10
const language = "Empmontag"
score = score + 5
~~~

A let binding is mutable. A const binding cannot be reassigned. Names cannot be redeclared in the same scope. Assignment searches the current scope and then its parents.

## 5. Expressions

Arithmetic follows conventional precedence: unary, multiplication/division/remainder, addition/subtraction, comparisons/equality, logical AND, logical OR. Parentheses override precedence.

The + operator adds numbers or concatenates if either operand is a string. Equality compares values. Logical operators short-circuit and return boolean values.

## 6. Functions

~~~emp
fn multiply(a, b) {
    return a * b
}
print(multiply(6, 7))
~~~

Functions are first-class values, capture their defining environment, and require an exact argument count. A function without an explicit return produces null.

## 7. Control flow

~~~emp
if score >= 10 {
    print("passed")
} else {
    print("try again")
}

while score < 20 {
    score = score + 1
}
~~~

Each block creates a lexical scope. The runtime applies a safety ceiling of one million loop iterations per while statement.

## 8. Built-ins

- print(...values): prints values separated by spaces.
- str(value): converts a value to its string representation.
- len(value): returns the length of a string.

## 9. Runtime errors

The runtime reports lexical, syntax, and execution errors, including undefined names, invalid assignment, wrong function arity, non-callable values, invalid numeric operands, and division by zero.

## 10. Compatibility and versioning

The 0.x series is experimental. Syntax and semantics may change before 1.0. A future stable release will define a compatibility policy, module format, package metadata, standard library, and platform ABI.

## 11. Local-first and media direction

Programs execute locally. The language core does not upload source files or media. Future media libraries must use explicit local file access and device-side processing by default. A web runtime may be limited by browser file permissions, codecs, memory, and CORS; native runtimes may expose broader local capabilities.

## 12. Source control policy

Empmontag is controlled by EMP. Publication of this specification does not grant permission to redistribute or modify proprietary runtime components. Runtime licensing will be published with an official distribution.
