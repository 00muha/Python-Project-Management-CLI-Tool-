"""User model and JSON conversion helpers."""

from dataclasses import dataclass, field

from models.person import Person


@dataclass
class User(Person):
    """A person who owns projects."""

    id: str
    name: str
    email: str
    project_ids: list[str] = field(default_factory=list)
    ID_PREFIX = "usr"

    def __post_init__(self) -> None:
        """Validate inherited person fields after dataclass initialization."""
        Person.__init__(self, self.name, self.email)

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Build a user from a JSON-compatible dictionary."""
        return cls(
            id=data["id"],
            name=data["name"],
            email=data["email"],
            project_ids=list(data.get("project_ids", [])),
        )

    def to_dict(self) -> dict:
        """Return the user as JSON-compatible data."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "project_ids": list(self.project_ids),
        }

    def __str__(self) -> str:
        """Return a concise user description for terminal output."""
        return f"{self.name} <{self.email}>"