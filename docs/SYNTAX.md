# Empmontag Syntax Guide (0.1)

## Variables

~~~emp
let title = "My first program"
const year = 2026
title = "Updated title"
~~~

## Output and strings

~~~emp
print("Hello")
print("أهلاً بك في Empmontag")
print("Line one\\nLine two")
~~~

## Math and comparisons

~~~emp
let total = (12 + 8) * 2
print(total)
print(total >= 40)
~~~

## Functions

~~~emp
fn greet(person) {
    return "Hello, " + person
}
print(greet("Youssef"))
~~~

## Conditions and loops

~~~emp
let temperature = 24
if temperature > 30 {
    print("hot")
} else {
    print("comfortable")
}

let i = 0
while i < 3 {
    print(i)
    i = i + 1
}
~~~

## Comments

~~~emp
// This is a comment
let ready = true
~~~

## Arrays and iteration

~~~emp
let values = [10, 20, 30]
append(values, 40)
print(values[0])
print(len(values))

for value in values {
    print(value)
}

for index in range(0, 3) {
    print(index)
}
~~~

## Starter standard library

~~~emp
print(type("text"))
print(abs(-12))
print(min(3, 8, 2))
print(max(3, 8, 2))
print(float(5))
print(int(5.8))
~~~
