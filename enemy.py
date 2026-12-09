"""Immutable enemy data backed by the public canonical record."""
from src.api import EnemyDefinition, Position


class Enemy:
    """Expose read-only identity, position, and nonnegative encounter penalty."""

    def __init__(self, enemy_id: str, position: Position, encounter_penalty: int) -> None:
        """Purpose: Save one enemy's checked ID, place, and cost.

        If removed: An Enemy could not be set up with its checked data.

        Concepts and algorithm: This uses data modeling and validation.
        EnemyDefinition checks the values, then this object keeps the safe
        values in private fields. All three values are needed by the level.
        """
        # This checks the ID, place, and cost; without it, bad data may be kept.
        checked = EnemyDefinition(enemy_id, position, encounter_penalty)
        # This keeps the checked ID; without it, the enemy has no saved ID.
        self._enemy_id = checked.enemy_id
        # This keeps the checked place; without it, the enemy has no place.
        self._position = checked.position
        # This keeps the checked cost; without it, the enemy has no penalty.
        self._encounter_penalty = checked.encounter_penalty

    @property
    def enemy_id(self) -> str:
        """Purpose: Give back this enemy's ID.

        If removed: Other code cannot read the enemy's ID.

        Concepts and algorithm: This is a read-only property. It returns the
        saved ID without changing it.
        """
        # Without this return, the caller gets no ID.
        return self._enemy_id

    @property
    def position(self) -> Position:
        """Purpose: Give back the place where this enemy starts.

        If removed: Other code cannot read the enemy's place.

        Concepts and algorithm: This is a read-only property. It returns the
        saved Position without changing it.
        """
        # Without this return, the caller gets no place.
        return self._position

    @property
    def encounter_penalty(self) -> int:
        """Purpose: Give back the cost of meeting this enemy.

        If removed: Other code cannot read the enemy's cost.

        Concepts and algorithm: This is a read-only property. It returns the
        saved number without changing it.
        """
        # Without this return, the caller gets no cost.
        return self._encounter_penalty
