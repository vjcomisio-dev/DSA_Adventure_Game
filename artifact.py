"""Immutable artifact data backed by the public canonical record."""

from src.api import ArtifactDefinition, Position


class Artifact:
    """Expose read-only canonical identity, position, and nonnegative value."""

    def __init__(self, artifact_id: str, position: Position, value: int) -> None:
        """Purpose: Store one artifact's ID, place, and points after checking them.

        If removed: An Artifact could not be set up with its checked data.

        Concepts and algorithm: This uses data modeling and validation.
        ArtifactDefinition checks the values, then this object keeps the safe
        values in private fields. The ID, place, and value must all be kept.
        """
        # This checks the ID, place, and value; without it, bad data may be kept.
        checked = ArtifactDefinition(artifact_id, position, value)
        # This keeps the checked ID; without it, the artifact has no saved ID.
        self._artifact_id = checked.artifact_id
        # This keeps the checked place; without it, the artifact has no place.
        self._position = checked.position
        # This keeps the checked points; without it, the artifact has no value.
        self._value = checked.value

    @property
    def artifact_id(self) -> str:
        """Purpose: Give back this artifact's ID.

        If removed: Other code cannot read the artifact's ID.

        Concepts and algorithm: This is a read-only property. It returns the
        saved ID without changing it.
        """
        # Without this return, the caller gets no ID.
        return self._artifact_id

    @property
    def position(self) -> Position:
        """Purpose: Give back the place where this artifact starts."""
        # Without this return, the caller gets no place.
        return self._position

    @property
    def value(self) -> int:
        """Purpose: Give back this artifact's point value."""
        # Without this return, the caller gets no point value.
        return self._value
