import unittest
from empmontag.interpreter import run, RuntimeErrorEmp
from empmontag.parser import parse

class RuntimeTests(unittest.TestCase):
    def execute(self, source):
        output = []
        run(source, output=output.append)
        return output

    def test_unicode(self):
        self.assertEqual(self.execute('print("مرحبا")'), ["مرحبا"])

    def test_precedence(self):
        self.assertEqual(self.execute("print(2 + 3 * 4)"), ["14"])

    def test_function(self):
        source = "fn add(a, b) {\n return a + b\n}\nprint(add(20, 22))"
        self.assertEqual(self.execute(source), ["42"])

    def test_constant(self):
        with self.assertRaises(RuntimeErrorEmp):
            self.execute("const x = 1\nx = 2")

    def test_loop_and_condition(self):
        source = "let n = 0\nwhile n < 3 {\n print(n)\n n = n + 1\n}\nif n == 3 {\n print(true)\n}"
        self.assertEqual(self.execute(source), ["0", "1", "2", "true"])

    def test_if_else_on_next_line(self):
        source = 'if false {\n print("wrong")\n}\nelse {\n print("else works")\n}'
        self.assertEqual(self.execute(source), ["else works"])

    def test_full_studio_sample(self):
        source = '''const language = "Empmontag"
let الاسم = "يوسف"
let الدرجات = [90, 85, 100, 75]
fn average(values) {
    let total = 0
    for value in values {
        total = total + value
    }
    return total / len(values)
}
let result = average(الدرجات)
print("Welcome to " + language)
print("Hello " + الاسم)
print("عدد الدرجات:")
print(len(الدرجات))
print("المتوسط:")
print(result)
if result >= 90 {
    print("Excellent!")
} else {
    print("Keep learning!")
}
print("Test completed successfully")'''
        self.assertEqual(self.execute(source), [
            "Welcome to Empmontag", "Hello يوسف", "عدد الدرجات:", "4",
            "المتوسط:", "87.5", "Keep learning!", "Test completed successfully"
        ])

    def test_arrays_and_indexing(self):
        self.assertEqual(self.execute('let xs = [4, 8, 12]\nprint(xs[1])\nprint(len(xs))'), ["8", "3"])

    def test_for_and_range(self):
        self.assertEqual(self.execute('for n in range(1, 4) {\n print(n)\n}'), ["1", "2", "3"])

    def test_array_append(self):
        self.assertEqual(self.execute('let xs = []\nappend(xs, "x")\nprint(xs)'), ["[x]"])

    def test_unicode_identifier(self):
        self.assertEqual(self.execute('let رسالة = "أهلاً"\nprint(رسالة)'), ["أهلاً"])

    def test_index_error(self):
        with self.assertRaises(RuntimeErrorEmp):
            self.execute('let xs = [1]\nprint(xs[2])')

    def test_range_limit(self):
        with self.assertRaises(RuntimeErrorEmp):
            self.execute('let xs = range(100001)')

    def test_cli_check_accepts_source(self):
        self.assertEqual(parse('print("ok")')[0], "program")

if __name__ == "__main__":
    unittest.main()
