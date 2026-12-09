"""Build a canonical level using the injected terrain generator."""

from collections import deque

from src.api import (
    ArtifactDefinition,
    CharacterDefinition,
    EnemyDefinition,
    LevelDefinition,
    LevelSpecification,
    Position,
    TerrainGeneratorContract,
    TerrainTopology,
)

_STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))


class LevelGenerator:
    """Use the supplied TerrainGeneratorContract; do not instantiate a replacement."""

    def __init__(self, terrain_generator: TerrainGeneratorContract) -> None:
        """Purpose: Save the terrain maker that this level maker must use.

        If removed: The level maker forgets which terrain maker was supplied.

        Concepts and algorithm: This is dependency injection. Another object
        is passed in and saved, so this class can use it without making a new
        terrain maker. The given object must follow TerrainGeneratorContract.
        """
        # Without this field, generate_level cannot use the supplied maker.
        self._terrain_generator = terrain_generator

    def generate_level(
        self, specification: LevelSpecification, seed: int
    ) -> LevelDefinition:
        """Purpose: Build a full starting level that follows the given rules.

        If removed: The game cannot ask this class to make a level.

        Concepts and algorithm: This assembles data from other parts. It asks
        for terrain, finds its floor cells, chooses the start and exit, places
        the required objects, and returns one LevelDefinition. Every placed
        object must be on a free floor cell and follow the given counts.
        """
        # Without this call, the level has no map from the supplied maker.
        terrain = self._terrain_generator.generate_terrain(
            specification.terrain_spec, seed
        )
        grid = terrain.terrain_rows  # Without this, the map cells cannot be checked.
        cells = []  # Without this list, floor places cannot be saved.
        for row in range(len(grid)):
            for column in range(len(grid[row])):
                if grid[row][column] == ".":
                    cells.append((row, column))  # Without this, a floor place is skipped.
        # Without endpoints, the level has no start or exit.
        start, exit_position = self._endpoints(specification, grid, cells)
        # Without these objects, the requested rewards and enemies are missing.
        artifacts, enemies = self._entities(specification, cells, start, exit_position)
        # Without this return, callers receive no finished level.
        return LevelDefinition(
            level_id=specification.level_id,  # Without this, the level has no ID.
            profile_id=specification.profile_id,  # Without this, the level has no profile.
            seed=seed,  # Without this, the level does not keep its seed.
            terrain=terrain,  # Without this, the level has no map.
            start=Position(start[0], start[1]),  # Without this, the explorer has no start.
            exit=Position(exit_position[0], exit_position[1]),  # Without this, there is no goal.
            character=CharacterDefinition(specification.agent_id),  # Without this, there is no explorer.
            artifacts=artifacts,  # Without this, the level has no rewards.
            enemies=enemies,  # Without this, the level has no enemies.
        )

    def _endpoints(self, specification, grid, cells):
        """Purpose: Pick a valid start and exit from the floor cells.

        If removed: A new level has no chosen start and exit.

        Concepts and algorithm: This uses neighbor counting and breadth-first
        search (BFS). Paths and trees use their end cells. Other maps may use a
        four-cell loop, or the farthest cell whose distance fits the rules.
        The two places must be floor cells and meet the route rules.
        """
        topology = specification.terrain_spec.topology  # Without this, the shape rule is unknown.
        leaves = []  # Without this list, path ends cannot be saved.
        for cell in cells:
            if self._degree(grid, cell) == 1:
                leaves.append(cell)  # Without this, a path end may be missed.
        if topology in (
            TerrainTopology.STRAIGHT_PATH,
            TerrainTopology.BENT_PATH,
            TerrainTopology.BRANCHING_TREE,
        ):
            # Without this, paths and trees may start or end at the wrong cells.
            return leaves[0], leaves[-1]
        if specification.require_alternate_path:
            # A 2x2 open block is a four-tile loop, so its corners are joined twice.
            loop = self._loop(grid)
            if loop is not None:
                return loop  # Without this, a required alternate route may be lost.
        # BFS gives the number of steps from the first floor to every reachable floor.
        distances = self._distances(grid, cells[0])
        far_cell = cells[0]  # This gives a safe starting choice if no distance fits.
        far_distance = 0  # Without this, the farthest allowed cell cannot be tracked.
        for cell in cells:
            distance = distances[cell]  # Without this, this cell's route length is unknown.
            if (
                specification.min_route_moves
                <= distance
                <= specification.max_route_moves
            ):
                if distance > far_distance:
                    far_cell = cell  # Without this, the better exit is not saved.
                    far_distance = distance  # Without this, a later closer cell may replace it.
        return cells[0], far_cell  # Without this, no start and exit are returned.

    def _degree(self, grid, cell):
        """Purpose: Count the floor cells next to one cell.

        If removed: The maker cannot find the end cells of paths and trees.

        Concepts and algorithm: This checks the four up, down, left, and right
        neighbors. A cell with one floor neighbor is an end cell.
        """
        row, column = cell  # Without this, the cell's place cannot be checked.
        degree = 0  # Without this, the neighbor count has no starting value.
        for dr, dc in _STEPS:
            r = row + dr  # Without this, the neighbor's row is not known.
            c = column + dc  # Without this, the neighbor's column is not known.
            if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] == ".":
                degree += 1  # Without this, a nearby floor is not counted.
        return degree  # Without this, the caller gets no neighbor count.

    def _loop(self, grid):
        """Purpose: Find a small square loop and return its opposite corners.

        If removed: The maker cannot use this simple loop for an alternate route.

        Concepts and algorithm: This scans each 2-by-2 group of cells. If all
        four are floor, they make a loop. Its opposite corners give two ways
        around. The loop must use only floor cells.
        """
        for row in range(len(grid) - 1):
            for column in range(len(grid[0]) - 1):
                if grid[row][column] != ".":
                    continue  # Without this, a wall could be used in a loop.
                if grid[row][column + 1] != ".":
                    continue  # Without this, a wall could be used in a loop.
                if grid[row + 1][column] != ".":
                    continue  # Without this, a wall could be used in a loop.
                if grid[row + 1][column + 1] != ".":
                    continue  # Without this, a wall could be used in a loop.
                # The opposite corners are joined by two paths around the square.
                return (row, column), (row + 1, column + 1)
        return None  # Without this, callers cannot tell that no loop was found.

    def _distances(self, grid, start):
        """Purpose: Find the shortest step count from one cell to each floor.

        If removed: The maker cannot choose an exit by route length.

        Concepts and algorithm: This is breadth-first search (BFS). A queue
        checks cells in order of distance, and a dictionary keeps each cell's
        distance so it is not checked twice. Walls are skipped.
        """
        distances = {start: 0}  # Without this, the start has no known distance.
        queue = deque([start])  # Without this, BFS has no first cell to check.
        while queue:
            row, column = queue.popleft()  # Without this, the next cell is not checked.
            for dr, dc in _STEPS:
                cell = (row + dr, column + dc)  # Without this, a neighbor cannot be checked.
                if cell in distances:
                    continue  # Without this, the same cell may be checked again.
                r, c = cell  # Without this, the neighbor's edges cannot be checked.
                if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] == ".":
                    distances[cell] = distances[(row, column)] + 1  # Without this, its route length is lost.
                    queue.append(cell)  # Without this, BFS will not check this floor's neighbors.
        return distances  # Without this, the caller gets no route lengths.

    def _entities(self, specification, cells, start, exit_position):
        """Purpose: Place the requested artifacts and enemies on free floors.

        If removed: New levels have no artifacts or enemies.

        Concepts and algorithm: This uses ordered placement. It first removes
        the start and exit from the list, then fills the next open spots with
        artifacts and enemies. IDs, counts, and values must match the rules.
        """
        free = []  # Without this list, free floor places cannot be collected.
        for cell in cells:
            if cell != start and cell != exit_position:
                free.append(cell)  # Without this, an available floor is skipped.
        artifacts = []  # Without this list, the rewards cannot be saved.
        for index in range(specification.artifact_count):
            if index >= len(free):
                break  # Without this, the code may use a place that does not exist.
            cell = free[index]  # Without this, the next reward has no place.
            artifacts.append(
                ArtifactDefinition(
                    f"artifact-{index}",
                    Position(cell[0], cell[1]),
                    specification.artifact_value_max,
                )
            )  # Without this, the new reward is not saved.
        first_enemy = specification.artifact_count  # This keeps enemies after the reward spots.
        enemies = []  # Without this list, the enemies cannot be saved.
        for number in range(specification.enemy_count):
            position = first_enemy + number
            if position >= len(free):
                break  # Without this, the code may use a place that does not exist.
            cell = free[position]  # Without this, the next enemy has no place.
            enemies.append(
                EnemyDefinition(
                    f"enemy-{number}",
                    Position(cell[0], cell[1]),
                    specification.enemy_penalty_max,
                )
            )  # Without this, the new enemy is not saved.
        return tuple(artifacts), tuple(enemies)  # Without this, callers get no placed objects.
