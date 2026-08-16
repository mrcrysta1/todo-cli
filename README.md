# todo-cli

A simple, dependency-free command-line to-do manager written in Python.

## Features

- Add, list, mark done, delete, and clear tasks
- Priorities (`high` / `medium` / `low`)
- Optional due dates (in days)
- Tags for organizing tasks
- Statistics overview, optionally broken down by priority
- Tasks persist to `~/.todo.json`

## Requirements

- Python 3.10+

No third-party packages needed.

## Installation

Clone and run directly, or add an alias:

```bash
git clone https://github.com/mrcrysta1/todo-cli.git
cd todo-cli
alias todo="python todo.py"
```

## Usage

```bash
# add a task
todo add "buy milk" -p high -t groceries

# add with a due date (in days)
todo add "write report" --due 3

# list pending tasks
todo list

# show everything including completed
todo list --all

# mark a task complete
todo done 1

# delete a task
todo delete 2

# clear all completed tasks
todo clear

# show statistics
todo stats

# show statistics by priority
todo stats --by-priority
```

Example output:

```
 1 [ ] medium write report due:2026-08-19
 2 [x] high   buy milk tags:groceries

1 pending, 1 done
```

## Configuration

Set the `TODO_FILE` environment variable to store tasks in a custom location:

```bash
export TODO_FILE=~/my-tasks.json
```

## Tests

```bash
python -m unittest discover -v
```

## License

[MIT](LICENSE)
