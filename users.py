"""User management and quota tracking."""
import logging
from dataclasses import dataclass

log = logging.getLogger(__name__)


@dataclass
class User:
    name: str
    quota: int
    executed: int = 0

    @property
    def remaining(self) -> int:
        return max(self.quota - self.executed, 0)


class UserManager:
    def __init__(self):
        self._users: dict[str, User] = {}

    def add_user(self, name: str, quota: int) -> User:
        if name in self._users:
            raise ValueError(f"User '{name}' already exists")
        self._users[name] = User(name, quota)
        log.info("User added: %s (quota=%d)", name, quota)
        return self._users[name]

    def get(self, name: str) -> User | None:
        return self._users.get(name)

    def set_quota(self, name: str, quota: int) -> None:
        self._users[name].quota = quota
        log.info("Quota for %s set to %d", name, quota)

    def has_quota(self, name: str) -> bool:
        user = self.get(name)
        return user is not None and user.remaining > 0

    def consume(self, name: str) -> None:
        self._users[name].executed += 1

    def reset_usage(self, name: str | None = None) -> None:
        """Reset one user's usage, or everyone's if name is None."""
        targets = [self._users[name]] if name else self._users.values()
        for user in targets:
            user.executed = 0
        log.info("Usage reset for %s", name or "all users")
