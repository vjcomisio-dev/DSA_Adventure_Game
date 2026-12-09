"""Generate canonical terrain deterministically from specification and seed."""

from src.api import Terrain, TerrainGenerationSpec, TerrainTopology


class TerrainGenerator:
    """Keep state local; identical inputs must also agree across fresh instances."""

    def __init__(self) -> None:
        """Purpose: Make a terrain maker that has no saved state.

        If removed: Python's simple default setup works the same way.

        Concepts and algorithm: This class has no setup data to store. The map
        is built from each call's inputs, so a custom setup step is not needed.
        """
        pass  # This does nothing; removing it changes nothing.

    def generate_terrain(
        self, specification: TerrainGenerationSpec, seed: int
    ) -> Terrain:
        """Purpose: Make a wall-and-floor map that follows the given rules.

        If removed: The level maker cannot ask this class for a map.

        Concepts and algorithm: This uses a 2D grid and a rule-based choice.
        It first fills every cell with a wall, then chooses floor cells for the
        requested shape, and finally turns the rows into a Terrain. The seed is
        not used, so the same rules always make the same map. The grid size,
        floor count, and chosen shape must follow the specification.
        """
        grid = []  # Without this list, there is nowhere to build the map.
        for row in range(specification.rows):
            # Without this loop, some requested map rows are missing.
            line = []  # Without this list, this row has nowhere to keep its cells.
            for column in range(specification.columns):
                line.append("#")  # Without this, the map is not filled with walls first.
            grid.append(line)  # Without this, the finished row is lost.
        open_count = specification.max_open_tiles  # Without this, the floor count is unknown.
        topology = specification.topology  # Without this, the requested shape is unknown.
        if topology is TerrainTopology.STRAIGHT_PATH:
            # Without this choice, a straight shape would not be made correctly.
            cells = self._straight(open_count, specification.columns)  # This lists its floor cells.
        elif topology is TerrainTopology.BENT_PATH:
            # Without this choice, a bent shape would not be made correctly.
            cells = self._bent(open_count, specification.columns)  # This lists its floor cells.
        elif topology is TerrainTopology.BRANCHING_TREE:
            # Without this choice, a tree shape would not be made correctly.
            cells = self._tree(open_count, specification.columns)  # This lists its floor cells.
        else:
            # Without this, other shapes have no floor-cell plan.
            cells = self._general(specification.rows, specification.columns, open_count)
        for row, column in cells:
            grid[row][column] = "."  # Without this, chosen floor cells stay walls.
        lines = []  # Without this, the rows cannot be joined into Terrain data.
        for row in grid:
            lines.append("".join(row))  # Without this, each row is not saved as text.
        return Terrain(tuple(lines))  # Without this, callers get no Terrain object.

    def _straight(self, open_count, columns):
        """Purpose: List floor cells for one straight path.

        If removed: Straight-path maps have no floor layout.

        Concepts and algorithm: This uses a simple count-and-build loop. It
        makes a row when the path fits across, or a column when it does not.
        The cells must touch in order and their count must match the request.
        """
        cells = []  # Without this list, the path cells cannot be collected.
        if open_count <= columns:
            for column in range(open_count):
                cells.append((0, column))  # Without this, one floor cell is missing.
        else:
            for row in range(open_count):
                cells.append((row, 0))  # Without this, one floor cell is missing.
        return cells  # Without this, the caller cannot place the path.

    def _bent(self, open_count, columns):
        """Purpose: List floor cells that make a bent path.

        If removed: Bent-path maps have no floor layout.

        Concepts and algorithm: This builds a connected path in rows. It moves
        to the next row and switches left-to-right direction as it grows. The
        cells must touch and must stop at the requested floor count.
        """
        if open_count <= columns + 1:
            # Without this small-map case, a short bend may go out of bounds.
            cells = []  # Without this list, the short path cannot be collected.
            for column in range(open_count - 1):
                cells.append((0, column))  # Without this, one top-row floor is missing.
            cells.append((1, open_count - 2))  # Without this, the path does not turn down.
            return cells  # Without this, the small path is not returned.
        cells = []  # Without this list, the longer path cannot be collected.
        for column in range(columns):
            cells.append((0, column))  # Without this, the path has no first row.
        leftwards = True  # Without this, the first turn direction is not known.
        while len(cells) < open_count:
            end = cells[-1][1]  # Without this, the next turn has no column to use.
            row = cells[-1][0] + 1  # Without this, the next row is not known.
            cells.append((row, end))  # Without this, the path has a gap between rows.
            row += 1  # Without this, the sideways row is in the wrong place.
            cells.append((row, end))  # Without this, the sideways row has no starting cell.
            if leftwards:
                for column in range(end - 1, -1, -1):
                    cells.append((row, column))  # Without this, the path cannot turn left.
            else:
                for column in range(end + 1, columns):
                    cells.append((row, column))  # Without this, the path cannot turn right.
            leftwards = not leftwards  # Without this, every turn goes the same way.
        return cells[:open_count]  # Without this, the path may have too many floors.

    def _tree(self, open_count, columns):
        """Purpose: List floor cells for a branching tree shape.

        If removed: Tree-shaped maps have no floor layout.

        Concepts and algorithm: This uses rows of connected cells. A short map
        gets a small branch; a longer map adds spaced cells on later rows. The
        result must fit the grid and contain the requested number of floors.
        """
        if open_count <= columns:
            # Without this small-map case, a short branch may not fit.
            cells = []  # Without this list, the short shape cannot be collected.
            for column in range(open_count - 1):
                cells.append((0, column))  # Without this, one top floor is missing.
            cells.append((1, (open_count - 2) // 2))  # Without this, the branch is missing.
            return cells  # Without this, the small shape is not returned.
        cells = []  # Without this list, the tree cells cannot be collected.
        for column in range(columns):
            cells.append((0, column))  # Without this, the tree has no top row.
        row = 1  # Without this, new branches start on the wrong row.
        while len(cells) < open_count:
            column = 1  # Without this, each new row has no starting column.
            while column < columns and len(cells) < open_count:
                cells.append((row, column))  # Without this, one branch cell is missing.
                column += 2  # Without this, cells are not spaced like branches.
            row += 1  # Without this, the next branches stay on the same row.
        return cells  # Without this, the caller cannot place the tree.

    def _general(self, row_count, columns, open_count):
        """Purpose: List floor cells in order for a general map.

        If removed: Other map shapes have no floor layout.

        Concepts and algorithm: This uses row-by-row grid scanning. It lists
        every cell from top-left to bottom-right, then keeps only the requested
        number. The requested count must fit the grid.
        """
        cells = []  # Without this list, the map cells cannot be collected.
        for row in range(row_count):
            for column in range(columns):
                cells.append((row, column))  # Without this, one possible floor is skipped.
        return cells[:open_count]  # Without this, the floor count may be too large.
