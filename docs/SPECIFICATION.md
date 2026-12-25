# Empmontag Language Specification — Core 0.1

Status: Draft reference specification  
Language: Empmontag  
Source extension: .emp  
Scope: General-purpose  
Source policy: Controlled by EMP

## 1. Design goals

Empmontag is an independent general-purpose programming language. It is not HTML, a markup language, or a video-only language. Media editing is intended to be provided by libraries in a later milestone.

The initial implementation is a tree-walk reference interpreter. This document defines the implemented 0.1 core. Future features must be specified before being treated as stable.

## 2. Source text and lexical rules

- Source files are UTF-8 text and use the .emp extension.
- String values and identifiers support Unicode, including Arabic.
- Newlines and semicolons separate statements.
- A line comment begins with // and continues to the end of the line.
- Strings use single or double quotes. Supported escapes are \\n, \\r, \\t, \\\\, \\" and \\'.
- Keywords: let, const, fn, return, if, else, while, for, in, true, false, null, and, or, not.
- Numeric literals are integers or decimal numbers.

## 3. Values

Core values are numbers, strings, booleans, null, arrays, and functions. Arrays are ordered, mutable sequences. Array indices are zero-based integers; negative indices follow Python-style indexing in preview 0.1.

## 4. Declarations and assignment

~~~emp
let score = 10
const language = "Empmontag"
score = score + 5
~~~

A let binding is mutable. A const binding cannot be reassigned. Names cannot be redeclared in the same scope. Assignment searches the current scope and then its parents. A const array binding prevents rebinding the name, but array contents can still be changed through built-ins.

## 5. Expressions and operators

Arithmetic follows conventional precedence: unary, multiplication/division/remainder, addition/subtraction, comparisons/equality, logical AND, logical OR. Parentheses override precedence.

- + adds numbers, concatenates if either operand is a string, and concatenates arrays when both operands are arrays.
- -, *, / and % operate on numbers.
- ==, !=, <, <=, > and >= compare values.
- and, or and not perform logical operations.
- Function calls use positional arguments.
- Array literals use [value, ...]; indexing uses array[index].

## 6. Statements

### Output
~~~emp
print("Hello", "Empmontag")
~~~

### Conditions
~~~emp
if score >= 10 {
    print("Passed")
} else {
    print("Try again")
}
~~~

### While loops
~~~emp
let count = 0
while count < 3 {
    print(count)
    count = count + 1
}
~~~

### For loops
~~~emp
for item in ["red", "green", "blue"] {
    print(item)
}
for n in range(1, 4) {
    print(n)
}
~~~

### Functions
~~~emp
fn add(a, b) {
    return a + b
}
print(add(4, 5))
~~~

Functions capture the environment in which they are declared. Preview 0.1 supports positional arguments.

## 7. Standard built-ins

- print(...): print values separated by spaces.
- str(value): convert a value to its string representation.
- len(value): return the length of a string or array.
- type(value): return number, string, boolean, null, array, function, or native-function.
- range(stop), range(start, stop), range(start, stop, step): create an integer array; results are limited to 100000 items.
- append(array, value): append a value and return the array.
- abs, min, max, int, float: basic numeric helpers.

## 8. Execution model and safety limits

The reference interpreter parses a complete source file and executes statements sequentially. while loops and for loops have execution limits. range results are capped. These limits are implementation safeguards, not a hardened sandbox. Do not execute untrusted programs.

## 9. CLI

~~~bash
python -m empmontag run path/to/program.emp
~~~

Requires Python 3.11 or newer.

## 10. Compatibility and known limitations

The preview specification and implementation may change before 1.0. Maps/objects, classes, modules/imports, package management, async execution, native compilation, debugger integration, and a stable cross-platform binary runtime are not implemented. Runtime diagnostics and source maps will improve in later previews.
