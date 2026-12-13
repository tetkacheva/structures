import unittest

from evaluator import evaluate_source

SETUP = '''
    values = [1, 2, 3]; k = 5; x = "outer"; calls = 0; reads = 0;
    function source() { set reads = reads + 1; return values };
    function stop_at_two(n) { set calls = calls + 1; if (n == 2) { exit(7) }; return n };
'''

class ListComprehensionsTests(unittest.TestCase):
    def test_results(self):
        cases = [
            ('lst = [n * n for n in values]', {'lst': [1, 4, 9]}),
            ('lst = [n * n for n in []]', {'lst': []}),
            ('lst = [n * k for n in values]', {'lst': [5, 10, 15]}),
            ('lst = [x * x for x in values]', {'lst': [1, 4, 9], 'x': 'outer'}),
            ('lst = [n for n in source()]', {'lst': [1, 2, 3], 'reads': 1})
        ]
        for source, expected in cases:
            with self.subTest(source=source):
                result, env = evaluate_source(SETUP + source)
                self.assertEqual(result, (None, None))
                self.assertEqual({key: env[key] for key in expected}, expected)
                self.assertNotIn('n', env)

    def test_exit(self):
        result, env = evaluate_source(SETUP + 'lst = [stop_at_two(n) for n in values]')
        self.assertEqual(result, (7, 'exit'))
        self.assertEqual(env['calls'], 2)
        self.assertNotIn('lst', env)
        self.assertNotIn('n', env)

    def test_invalid_type(self):
        for source in ('3', '"xyz"', 'false', 'null', '{"a": 1}', 'source'):
            with self.subTest(source=source), self.assertRaisesRegex(TypeError, 'List comprehension list source must be a list.'):
                evaluate_source(SETUP + f'lst = [n for n in {source}]')


if __name__ == '__main__':
    unittest.main()
