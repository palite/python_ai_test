# Task Scheduler

A small backend service that lets users submit tasks, runs them daily at a
scheduled time, and limits how many tasks each user can run per day (quota).

## Requirements

- Python 3.10 or newer
- No third-party packages (standard library only)

## Project structure

```
taskscheduler/
├── main.py             # entry point: sets up users and tasks, starts the scheduler
├── user_manager.py     # users, quotas, usage tracking and reset
├── task_registry.py    # Task definition + registry of available actions
├── task_scheduler.py   # scheduling loop, quota checks, daily reset
└── README.md
```

## How to run

1. Put all the `.py` files in the same folder.
2. (Optional) create a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   ```

3. Run the demo:

   ```bash
   python main.py
   ```

   By default `main.py` simulates the clock hitting 12:00 once, so you will
   see the three sample tasks execute in the log and then the program exits.

### Run it for real (continuous)

In `main.py`, replace the demo line at the bottom:

```python
scheduler.tick(datetime.datetime(2026, 12, 1, 12, 0))
```

with:

```python
scheduler.run_forever()
```

Now the scheduler checks the real clock every second and runs each task when
its `time` (HH:MM) arrives. Stop it with `Ctrl+C`.

Tip: to see it work quickly, set a task's `time` to one or two minutes from now.

## Configuration

### Users and quota

```python
users = UserManager()
users.add_user("alice", quota=3)   # alice may run 3 tasks per day
users.add_user("bob", quota=5)
users.set_quota("alice", 10)       # change quota later
```

### Tasks

Tasks are built from a dictionary, so parameters are fully configurable:

```python
scheduler.add_task(Task.from_dict({
    "user": "alice",
    "time": "12:00",                       # HH:MM, 24-hour, runs every day
    "action": "sync",                      # must be a registered action
    "params": {"target": "/data/x"},       # passed to the action handler
}))
```

A user can have many tasks, including several at the same time. Each task
counts against that user's quota separately.

### Adding a new action

Write a function that takes `(user, params)` and register it in
`task_registry.py`:

```python
@registry.register("compress")
def compress(user, params):
    log.info("[%s] compressing %s", user, params["target"])
```

Then use `"action": "compress"` in a task. The built-in `sync`, `backup` and
`delete` actions only log a message; put your real logic inside them.

## Behavior notes

- **Quota:** only successful runs count. A task that raises an error is logged
  with a traceback and does not use up quota.
- **Daily reset:** on the first tick of each new day, every user's usage is
  reset to 0.
- **No duplicates:** a task runs at most once per scheduled minute, even if the
  loop ticks many times in that minute.
- **Skipped tasks** are logged as warnings or errors: quota exceeded, unknown
  user, or unknown action.
- **State is in memory.** Restarting the program clears usage counters and the
  task list. Add a database or file storage if you need persistence.

## Logging

All modules use Python's `logging` module. The format and level are set in
`main.py`:

```python
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
)
```

To also write logs to a file, add `filename="scheduler.log"` to `basicConfig`.

## Troubleshooting

**`ImportError: cannot import name ... from 'tasks'`** — another installed
package has the same name as one of your modules. This project uses unique
module names (`task_registry`, `user_manager`, `task_scheduler`) to avoid that.
Make sure no old `tasks.py`, `users.py` or `scheduler.py` files are left in the
folder, and delete any stale `__pycache__` directory.
