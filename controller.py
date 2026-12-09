"""Select one public action from each immutable world observation."""

import heapq

from src.api import WorldAction, WorldActionType, WorldSnapshot

# Without these moves, search cannot try all four directions.
_STEPS = (
    (WorldActionType.MOVE_NORTH, -1, 0),
    (WorldActionType.MOVE_SOUTH, 1, 0),
    (WorldActionType.MOVE_WEST, 0, -1),
    (WorldActionType.MOVE_EAST, 0, 1),
)


class AgentController:
    """A new controller is constructed for each run; arrival still needs EXIT."""

    def __init__(self) -> None:
        """Purpose: Make a controller with no saved plan.

        If removed: Python's simple default setup works the same way.

        Concepts and algorithm: The search uses only the new snapshot each
        time, so this object has no setup data to store.
        """
        # This does nothing; removing it changes nothing.

    def choose_action(self, state: WorldSnapshot, agent_id: str) -> WorldAction:
        """Purpose: Choose one safe action from the explorer's current view.

        If removed: The game has no way to ask what the explorer should do.

        Concepts and algorithm: This uses a weighted path search. It exits when
        already at the goal, otherwise it asks _search for the first action on
        a low-cost route. It may collect a good artifact along the way. The
        returned action must be allowed and fit the time limits.
        """
        here = (
            state.agent_position.row,
            state.agent_position.column,
        )  # Without this, the current cell cannot be compared with the goal.
        goal = (
            state.exit_position.row,
            state.exit_position.column,
        )  # Without this, the goal is unknown.
        if here == goal:
            # Without this, the explorer would not finish after reaching the exit.
            return WorldAction(WorldActionType.EXIT)
        # Without a route search, the controller does not know which way to go.
        action, arrival = self._search(
            state
        )  # Without this, the first move and arrival turn are unknown.
        if action is None:
            if WorldActionType.WAIT in state.allowed_actions:
                # Without this, a stuck explorer cannot safely wait when allowed.
                return WorldAction.wait()
            # This gives a fallback action; without it, no action is returned.
            return WorldAction(WorldActionType.MOVE_NORTH)
        # Without this check, a useful artifact at this cell may be missed.
        collect = self._collect_here(state, here, arrival)
        if collect is not None:
            # Without this, the chosen useful collection action is ignored.
            return collect
        # Without this, the route's first move is not sent to the game.
        return action

    def _collect_here(self, state, here, arrival):
        """Purpose: Pick up a good artifact at the explorer's current cell.

        If removed: The controller never chooses to collect artifacts.

        Concepts and algorithm: This uses a simple rule check, not a search.
        It collects only when allowed, not already collected, worth more than
        the deduction, safe from patrols, and when time remains to exit.
        """
        if WorldActionType.COLLECT not in state.allowed_actions:
            # Without this, the controller may try a forbidden collection.
            return None
        # Keep one turn in reserve for the EXIT after any collection.
        if arrival + 1 >= state.max_turns:
            # Without this, collection may use the last allowed turn.
            return None
        if state.deadline_turn is not None and arrival + 1 >= state.deadline_turn:
            # Without this, collection may miss the deadline.
            return None
        if self._blocked(self._patrols(state), here, state.turn + 1):
            # Without this, the explorer may collect where a patrol will stand.
            return None
        for artifact in state.level.artifacts:
            if artifact.artifact_id in state.collected_artifact_ids:
                # Without this, the controller may try to collect it twice.
                continue
            if (artifact.position.row, artifact.position.column) != here:
                # Without this, an artifact at another cell may be picked by mistake.
                continue
            # A pickup only pays off when its value beats the deduction rate.
            if artifact.value <= state.deduction_rate:
                # Without this, a low-value pickup may lower the score.
                continue
            # Without this return, a good artifact on this cell is not collected.
            return WorldAction(WorldActionType.COLLECT, target_id=artifact.artifact_id)
        # Without this, the caller cannot tell that no artifact should be picked up.
        return None

    def _search(self, state):
        """Purpose: Find a low-cost safe route and its first action.

        If removed: The controller cannot plan a route to the exit.

        Concepts and algorithm: This is Dijkstra's algorithm on a graph of
        game states. A state holds the cell, defeated enemies, and turn. A
        min-heap checks the lowest-cost state first. Moves and waits cost one;
        fighting also adds the enemy penalty. Walls, enemies, patrols, deadlines,
        and the turn limit are checked before adding a next state. The route
        must reach the exit in time.
        """
        rows = (
            state.terrain.terrain_rows
        )  # Without this, walls and floors cannot be checked.
        start = (
            state.agent_position.row,
            state.agent_position.column,
        )  # Without this, search has no start.
        goal = (
            state.exit_position.row,
            state.exit_position.column,
        )  # Without this, search has no goal.
        patrols = self._patrols(state)  # Without this, moving dangers are ignored.
        statics = self._statics(state)  # Without this, blocking enemies are unknown.

        defeated = []  # Without this, search does not know defeated enemies.
        for index, (enemy_id, spot, penalty) in enumerate(statics):
            if enemy_id in state.defeated_enemy_ids:
                defeated.append(
                    index
                )  # Without this, a defeated enemy may block the route.
        defeated = tuple(
            defeated
        )  # Without this, this state cannot be safely used as a key.

        best = {
            (start, defeated, state.turn): 0
        }  # Without this, the start has no known cost.
        first_action = {}  # Without this, the first move of a route cannot be saved.
        heap = [
            (0, start, defeated, state.turn)
        ]  # Without this, Dijkstra has no state to check.
        while heap:
            weight, cell, defeated, turn = heapq.heappop(
                heap
            )  # This checks the cheapest state next.
            if best[(cell, defeated, turn)] != weight:
                continue  # Without this, an old, worse route may be checked again.
            if cell == goal:
                return first_action[
                    (cell, defeated, turn)
                ], turn  # Without this, the route is not returned.
            next_turn = turn + 1  # Without this, the next action's time is unknown.
            if next_turn >= state.max_turns:
                continue  # Without this, search may go past the action limit.
            if state.deadline_turn is not None and next_turn >= state.deadline_turn:
                continue  # Without this, search may go past the deadline.
            for kind, dr, dc in _STEPS:
                target = (
                    cell[0] + dr,
                    cell[1] + dc,
                )  # Without this, the next cell is not known.
                if not self._open(rows, target):
                    continue  # Without this, moves could enter walls or leave the map.
                if self._enemy_at(statics, defeated, target):
                    continue  # Without this, moves could enter a blocking enemy's cell.
                # Patrols move after every action, so check this turn and the next one.
                if self._blocked(patrols, target, turn):
                    continue  # Without this, a patrol already on the path may be missed.
                if self._blocked(patrols, target, next_turn):
                    continue  # Without this, a patrol moving onto the path may be missed.
                move = WorldAction(kind)  # Without this, search has no move to save.
                # This adds the safe move as a possible next state.
                self._consider(
                    best,
                    first_action,
                    heap,
                    (cell, defeated, turn),
                    (target, defeated, next_turn),
                    move,
                    weight,
                    0,
                )
            # A patrol may land on this tile, so neither waiting nor fighting is legal.
            if self._blocked(patrols, cell, next_turn):
                continue  # Without this, waiting or fighting under a patrol may be planned.
            if WorldActionType.WAIT in state.allowed_actions:
                wait = (
                    WorldAction.wait()
                )  # Without this, search has no wait action to save.
                # This lets the route pause when waiting is allowed.
                self._consider(
                    best,
                    first_action,
                    heap,
                    (cell, defeated, turn),
                    (cell, defeated, next_turn),
                    wait,
                    weight,
                    0,
                )
            for index, (enemy_id, spot, penalty) in enumerate(statics):
                if index in defeated:
                    continue  # Without this, search may fight an enemy twice.
                if abs(spot[0] - cell[0]) + abs(spot[1] - cell[1]) != 1:
                    continue  # Without this, search may fight an enemy too far away.
                # Defeating a blocker costs one turn plus its penalty, like the score rule.
                # Without this update, a defeated enemy still blocks later states.
                after = self._defeated_after(defeated, index)
                engage = WorldAction(
                    WorldActionType.ENGAGE, target_id=enemy_id
                )  # This names the enemy.
                # This adds the fight and its cost as a possible next state.
                self._consider(
                    best,
                    first_action,
                    heap,
                    (cell, defeated, turn),
                    (cell, after, next_turn),
                    engage,
                    weight,
                    penalty,
                )
        return None, None  # Without this, callers cannot tell that no route was found.

    def _consider(self, best, first_action, heap, parent, new, action, weight, penalty):
        """Purpose: Save a next step when it gives a better route to a state.

        If removed: The search cannot add or improve its possible routes.

        Concepts and algorithm: This is the relax step in Dijkstra's algorithm.
        It compares route costs, keeps the cheaper one, remembers the first
        action, and adds the new state to the min-heap.
        """
        total = weight + 1 + penalty  # Without this, the new route has no total cost.
        if new in best and best[new] <= total:
            return  # Without this, a same-cost or worse route wastes search time.
        best[new] = total  # Without this, the best known cost is lost.
        if parent in first_action:
            first_action[new] = first_action[
                parent
            ]  # Without this, later states lose the first move.
        else:
            first_action[new] = (
                action  # Without this, the first state has no first move.
            )
        heapq.heappush(
            heap, (total, new[0], new[1], new[2])
        )  # Without this, the new state is never checked.

    def _defeated_after(self, defeated, index):
        """Purpose: Make a sorted list of defeated enemies with one more added.

        If removed: Search cannot track an enemy after fighting it.

        Concepts and algorithm: This copies the old list, adds one index, sorts
        it, and changes it to a tuple. The tuple is steady and can be used in a
        search-state key.
        """
        updated = list(defeated)  # Without a copy, the old state could be changed.
        updated.append(index)  # Without this, the new enemy is not marked defeated.
        updated.sort()  # Without this, the same set can have different orders.
        return tuple(updated)  # Without this, the state cannot be safely used as a key.

    def _open(self, rows, cell):
        """Purpose: Check that a cell is inside the map and is a floor.

        If removed: Search cannot keep moves out of walls and map edges.

        Concepts and algorithm: This uses a bounds check and a floor check.
        All four edges must be checked before the cell is read.
        """
        row, column = cell  # Without this, the cell's row and column are unknown.
        return (
            0 <= row < len(rows)
            and 0 <= column < len(rows[0])
            and rows[row][column] == "."
        )  # Without this check, walls and cells outside the map may be used.

    def _patrols(self, state):
        """Purpose: Make a short list of each patrol's path and start point.

        If removed: The controller cannot check where patrols will move.

        Concepts and algorithm: This copies the path and starting phase from
        each patrol. The search needs both to find its place at a chosen turn.
        """
        result = []  # Without this list, patrol data cannot be collected.
        for patrol in state.level.patrols:
            result.append(
                (patrol.positions, patrol.initial_phase)
            )  # Without this, one patrol is missed.
        return result  # Without this, the search gets no patrol list.

    def _blocked(self, patrols, cell, phase):
        """Purpose: Check whether a patrol will stand on a cell at a given turn.

        If removed: The route may walk into a moving enemy.

        Concepts and algorithm: This checks each repeating patrol path. The
        modulo (%) operation wraps the turn back to a place in that path.
        """
        for positions, initial in patrols:
            # Without this, the patrol's place for this turn is not known.
            spot = positions[(initial + phase) % len(positions)]
            if (spot.row, spot.column) == cell:
                return True  # Without this, a blocked cell may be treated as safe.
        return False  # Without this, the caller gets no answer when the cell is clear.

    def _statics(self, state):
        """Purpose: List enemies that stay still and can block floor cells.

        If removed: Search cannot see or plan around static enemies.

        Concepts and algorithm: This uses a set to quickly mark patrol enemies,
        then skips them while listing the still enemies. A moving enemy must
        not be counted twice as both a patrol and a static blocker.
        """
        moving = set()  # Without this set, patrol enemies cannot be marked.
        for patrol in state.level.patrols:
            moving.add(
                patrol.enemy_id
            )  # Without this, this patrol may be counted as still.
        result = []  # Without this list, still enemies cannot be saved.
        for enemy in state.level.enemies:
            if enemy.enemy_id in moving:
                continue  # Without this, a patrol enemy may be counted twice.
            spot = (
                enemy.position.row,
                enemy.position.column,
            )  # Without this, its blocking cell is unknown.
            result.append(
                (enemy.enemy_id, spot, enemy.encounter_penalty)
            )  # Without this, one enemy is missed.
        return result  # Without this, search gets no list of still enemies.

    def _enemy_at(self, statics, defeated, cell):
        """Purpose: Check whether an undefeated still enemy is on a cell.

        If removed: Search may try to move onto a blocking enemy.

        Concepts and algorithm: This scans the enemy list and checks both the
        cell and defeated list. Defeated enemies no longer block the route.
        """
        for index, (enemy_id, spot, penalty) in enumerate(statics):
            if index not in defeated and spot == cell:
                return True  # Without this, the blocking enemy is not reported.
        return False  # Without this, the caller gets no answer when the cell is clear.
