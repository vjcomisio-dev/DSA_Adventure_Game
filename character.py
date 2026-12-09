"""Immutable character identity backed by the public canonical record."""

from src.api import CharacterDefinition


class Character:
    """Character(agent_id); expose a read-only str agent_id property."""

    def __init__(self, agent_id: str) -> None:
        """Purpose: Save the explorer's checked ID.

        If removed: A Character cannot store its ID when it is made.
        CharacterDefinition checks the ID, and this object keeps the safe copy.
        The ID must be a valid text value.
        """
        # The public record validates the ID and hands back a safe copy.
        checked = CharacterDefinition(agent_id)
        # Without this, the checked ID is not kept by this Character.
        self._agent_id = checked.agent_id

    @property
    def agent_id(self) -> str:
        """Purpose: Give back the explorer's ID.

        If removed: Other code cannot read the explorer's ID.
        """
        # Without this return, the caller gets no ID.
        return self._agent_id
