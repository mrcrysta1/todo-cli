import json
import tempfile
import unittest
from pathlib import Path

import todo


class TodoCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False)
        self.tmp.close()
        todo.DATA_FILE = Path(self.tmp.name)

    def tearDown(self):
        Path(self.tmp.name).unlink(missing_ok=True)

    def test_add_and_load(self):
        todo.cmd_add(
            argparse_args(text="buy milk", priority="high", due=None, tag=["groceries"])
        )
        todos = todo.load()
        self.assertEqual(len(todos), 1)
        self.assertEqual(todos[0].text, "buy milk")
        self.assertEqual(todos[0].priority, "high")
        self.assertEqual(todos[0].tags, ["groceries"])

    def test_done_marks_complete(self):
        todo.cmd_add(argparse_args(text="task", priority="medium", due=None, tag=[]))
        todo.cmd_done(argparse_args(id=1))
        self.assertTrue(todo.load()[0].completed)

    def test_delete_removes_task(self):
        todo.cmd_add(argparse_args(text="a", priority="medium", due=None, tag=[]))
        todo.cmd_add(argparse_args(text="b", priority="medium", due=None, tag=[]))
        todo.cmd_delete(argparse_args(id=1))
        todos = todo.load()
        self.assertEqual(len(todos), 1)
        self.assertEqual(todos[0].text, "b")

    def test_clear_removes_completed(self):
        todo.cmd_add(argparse_args(text="a", priority="medium", due=None, tag=[]))
        todo.cmd_add(argparse_args(text="b", priority="medium", due=None, tag=[]))
        todo.cmd_done(argparse_args(id=1))
        todo.cmd_clear(argparse_args(id=1))
        todos = todo.load()
        self.assertEqual(len(todos), 1)
        self.assertFalse(todos[0].completed)


def argparse_args(**kwargs):
    class Args:
        pass

    args = Args()
    for k, v in kwargs.items():
        setattr(args, k, v)
    return args


if __name__ == "__main__":
    unittest.main()
