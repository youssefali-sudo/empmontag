import unittest
from empmontag.interpreter import run, RuntimeErrorEmp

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
        with self.assertRaises(RuntimeErrorEmp): self.execute("const x = 1\nx = 2")
    def test_loop_and_condition(self):
        source = "let n = 0\nwhile n < 3 {\n print(n)\n n = n + 1\n}\nif n == 3 {\n print(true)\n}"
        self.assertEqual(self.execute(source), ["0", "1", "2", "true"])

if __name__ == "__main__": unittest.main()
