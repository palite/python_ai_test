"""Task definition and action registry."""
import itertools
import logging
from dataclasses import dataclass, field
from typing import Callable

log = logging.getLogger(__name__)
_ids = itertools.count(1)


@dataclass
class Task:
    user: str
    time: str                      # "HH:MM"
    action: str
    params: dict = field(default_factory=dict)
    id: int = field(default_factory=lambda: next(_ids))

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Build a task from config, e.g.
        {'user': 'alice', 'time': '12:00', 'action': 'sync',
         'params': {'target': '/data/x'}}"""
        return cls(data["user"], data["time"], data["action"], data.get("params", {}))


class ActionRegistry:
    """Maps action names to handler functions: handler(user, params)."""

    def __init__(self):
        self._handlers: dict[str, Callable[[str, dict], None]] = {}

    def register(self, name: str):
        def decorator(fn):
            self._handlers[name] = fn
            return fn
        return decorator

    def get(self, name: str):
        return self._handlers.get(name)


registry = ActionRegistry()


@registry.register("sync")
def sync(user, params):
    log.info("[%s] syncing %s", user, params.get("target"))


@registry.register("backup")
def backup(user, params):
    log.info("[%s] backing up %s", user, params.get("target"))


@registry.register("delete")
def delete(user, params):
    log.info("[%s] deleting %s", user, params.get("target"))
