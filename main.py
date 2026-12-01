import datetime
import logging

from task_scheduler import Scheduler
from task_registry import Task, registry
from user_manager import UserManager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
)

users = UserManager()
users.add_user("alice", quota=3)
users.add_user("bob", quota=5)

scheduler = Scheduler(users, registry)

task_configs = [
    {"user": "alice", "time": "12:00", "action": "sync",   "params": {"target": "/data/x"}},
    {"user": "bob",   "time": "12:00", "action": "backup", "params": {"target": "/srv/y"}},
    {"user": "alice", "time": "12:00", "action": "delete", "params": {"target": "/tmp/z"}},
]
for cfg in task_configs:
    scheduler.add_task(Task.from_dict(cfg))

if __name__ == "__main__":
    # Demo: simulate the clock hitting 12:00. In real use: scheduler.run_forever()
    scheduler.tick(datetime.datetime(2026, 12, 1, 12, 0))
