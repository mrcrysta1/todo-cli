#!/usr/bin/env python3
"""todo-cli: a simple command-line to-do manager."""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

DATA_FILE = Path(os.environ.get("TODO_FILE", Path.home() / ".todo.json"))


class Todo:
    def __init__(self, text, priority="medium", due_days=None, tags=None, completed=False):
        self.text = text
        self.priority = priority
        self.due = (datetime.now() + timedelta(days=due_days)).isoformat() if due_days else None
        self.tags = tags or []
        self.completed = completed
        self.created = datetime.now().isoformat()

    def to_dict(self):
        return {
            "text": self.text,
            "priority": self.priority,
            "due": self.due,
            "tags": self.tags,
            "completed": self.completed,
            "created": self.created,
        }

    @classmethod
    def from_dict(cls, data):
        todo = cls(data["text"])
        todo.priority = data.get("priority", "medium")
        todo.due = data.get("due")
        todo.tags = data.get("tags", [])
        todo.completed = data.get("completed", False)
        todo.created = data.get("created", datetime.now().isoformat())
        return todo


def load():
    if not DATA_FILE.exists():
        return []
    try:
        return [Todo.from_dict(d) for d in json.loads(DATA_FILE.read_text(encoding="utf-8"))]
    except (json.JSONDecodeError, OSError):
        return []


def save(todos):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps([t.to_dict() for t in todos], indent=2), encoding="utf-8")


def sort_key(todo):
    order = {"high": 0, "medium": 1, "low": 2}
    return (todo.completed, order.get(todo.priority, 1), todo.created)


def print_todo(i, todo):
    status = "[x]" if todo.completed else "[ ]"
    due = f" due:{todo.due[:10]}" if todo.due else ""
    tags = f" tags:{','.join(todo.tags)}" if todo.tags else ""
    print(f"{i:>2} {status} {todo.priority:<6} {todo.text}{due}{tags}")


def cmd_add(args):
    todos = load()
    todos.append(Todo(args.text, args.priority, args.due, args.tag))
    save(todos)
    print(f"added: {args.text}")


def cmd_list(args):
    todos = load()
    todos.sort(key=sort_key)
    if args.all:
        shown = todos
    else:
        shown = [t for t in todos if not t.completed]
    if not shown:
        print("no tasks. add one with: todo add 'buy milk'")
        return
    for i, t in enumerate(shown, 1):
        print_todo(i, t)
    pending = sum(1 for t in todos if not t.completed)
    done = len(todos) - pending
    print(f"\n{pending} pending, {done} done")


def cmd_done(args):
    todos = load()
    if not 1 <= args.id <= len(todos):
        sys.exit(f"error: no task with id {args.id}")
    todos[args.id - 1].completed = True
    save(todos)
    print(f"done: {todos[args.id - 1].text}")


def cmd_delete(args):
    todos = load()
    if not 1 <= args.id <= len(todos):
        sys.exit(f"error: no task with id {args.id}")
    removed = todos.pop(args.id - 1)
    save(todos)
    print(f"deleted: {removed.text}")


def cmd_clear(args):
    todos = load()
    done = [t for t in todos if t.completed]
    save([t for t in todos if not t.completed])
    print(f"cleared {len(done)} completed task(s)")


def cmd_stats(args):
    todos = load()
    total = len(todos)
    done = sum(1 for t in todos if t.completed)
    pending = total - done
    by_priority = {}
    for t in todos:
        key = t.priority
        by_priority[key] = by_priority.get(key, 0) + 1
    print(f"total:     {total}")
    print(f"pending:   {pending}")
    print(f"completed: {done}")
    if args.by_priority and total:
        print("by priority:")
        for p in ("high", "medium", "low"):
            if p in by_priority:
                print(f"  {p:<6} {by_priority[p]}")
        if len(by_priority) < 3:
            print(f"  {'low':<6} {by_priority.get('low', 0)}")


def main():
    parser = argparse.ArgumentParser(prog="todo", description="A simple command-line to-do manager.")
    sub = parser.add_subparsers(dest="command")

    p_add = sub.add_parser("add", help="add a new task")
    p_add.add_argument("text")
    p_add.add_argument("-p", "--priority", choices=["high", "medium", "low"], default="medium")
    p_add.add_argument("-d", "--due", type=int, metavar="DAYS", help="days until due")
    p_add.add_argument("-t", "--tag", action="append", default=[], help="add a tag (repeatable)")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="list tasks")
    p_list.add_argument("-a", "--all", action="store_true", help="show completed tasks too")
    p_list.set_defaults(func=cmd_list)

    p_done = sub.add_parser("done", help="mark a task complete")
    p_done.add_argument("id", type=int)
    p_done.set_defaults(func=cmd_done)

    p_del = sub.add_parser("delete", help="delete a task")
    p_del.add_argument("id", type=int)
    p_del.set_defaults(func=cmd_delete)

    p_clear = sub.add_parser("clear", help="remove all completed tasks")
    p_clear.set_defaults(func=cmd_clear)

    p_stats = sub.add_parser("stats", help="show task statistics")
    p_stats.add_argument("-p", "--by-priority", action="store_true", help="break down by priority")
    p_stats.set_defaults(func=cmd_stats)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return
    args.func(args)


if __name__ == "__main__":
    main()
