"""Simple minute-based scheduler."""
import datetime
import logging
import time

from task_registry import ActionRegistry, Task
from user_manager import UserManager

log = logging.getLogger(__name__)


class Scheduler:
    def __init__(self, users: UserManager, registry: ActionRegistry):
        self.users = users
        self.registry = registry
        self.tasks: list[Task] = []
        self._ran: set[tuple[int, str]] = set()   # (task_id, "YYYY-MM-DD HH:MM")
        self._current_day: datetime.date | None = None

    def add_task(self, task: Task) -> Task:
        self.tasks.append(task)
        log.info("Task #%d scheduled: %s for %s at %s",
                 task.id, task.action, task.user, task.time)
        return task

    def tick(self, now: datetime.datetime | None = None) -> None:
        """Run every task due at `now` (a user may have many at once)."""
        now = now or datetime.datetime.now()
        self._roll_day(now)
        hhmm, stamp = now.strftime("%H:%M"), now.strftime("%Y-%m-%d %H:%M")

        for task in self.tasks:
            if task.time != hhmm or (task.id, stamp) in self._ran:
                continue
            self._ran.add((task.id, stamp))
            self._execute(task)

    def _roll_day(self, now: datetime.datetime) -> None:
        """On the first tick of a new day, reset every user's quota usage."""
        today = now.date()
        if self._current_day is None:
            self._current_day = today
        elif today != self._current_day:
            log.info("New day (%s): resetting quotas", today)
            self.users.reset_usage()
            self._ran.clear()
            self._current_day = today

    def _execute(self, task: Task) -> None:
        if self.users.get(task.user) is None:
            log.error("Task #%d skipped: unknown user '%s'", task.id, task.user)
            return
        if not self.users.has_quota(task.user):
            log.warning("Task #%d skipped: %s has exceeded quota", task.id, task.user)
            return
        handler = self.registry.get(task.action)
        if handler is None:
            log.error("Task #%d skipped: unknown action '%s'", task.id, task.action)
            return
        try:
            log.info("Task #%d executing %s for %s", task.id, task.action, task.user)
            handler(task.user, task.params)
        except Exception:
            log.exception("Task #%d failed", task.id)
            return
        self.users.consume(task.user)   # only successful runs count against quota

    def run_forever(self, interval: float = 1.0) -> None:
        log.info("Scheduler started")
        while True:
            self.tick()
            time.sleep(interval)
