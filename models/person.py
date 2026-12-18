"""Shared person model."""


class Person:
    """Represent a person with a name and email address."""

    def __init__(self, name: str, email: str) -> None:
        """Create a person after validating their contact details."""
        self.name = name
        self.email = email

    @property
    def name(self) -> str:
        """Return the person's display name."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Set a non-empty display name."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Name cannot be empty")
        self._name = cleaned

    @property
    def email(self) -> str:
        """Return the person's email address."""
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        """Set a basic, non-empty email address."""
        cleaned = value.strip()
        if cleaned and (
            "@" not in cleaned or cleaned.startswith("@") or cleaned.endswith("@")
        ):
            raise ValueError("Email must contain a valid @ separator")
        self._email = cleaned