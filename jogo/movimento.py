from collections import deque
from dataclasses import dataclass, field
from random import choice


@dataclass
class Worm:
    body: list[tuple[int, int]]
    direction: tuple[int, int]
    pending: deque[tuple[int, int]] = field(default_factory=deque)
    fruits_eaten: int = field(default=0, init=False)

    def queue_direction(self, requested, moving):
        if requested is None or len(self.pending) >= 2:
            return False
        previous = self.pending[-1] if self.pending else self.direction
        if requested == (-previous[0], -previous[1]):
            return False
        if requested == previous and (moving or self.pending):
            return False
        self.pending.append(requested)
        return True


def advance(worms, food, columns, rows):
    """Resolve one simultaneous move. A collision leaves both bodies in place."""
    next_heads = []
    occupied = set()
    paths = set()
    for worm in worms:
        head = worm.body[0]
        dx, dy = worm.pending[0] if worm.pending else worm.direction
        column, row = head[0] + dx, head[1] + dy
        next_head = (column, row)
        if not (0 <= column < columns and 0 <= row < rows):
            return False
        if next_head in next_heads or (next_head, head) in paths:
            return False
        next_heads.append(next_head)
        paths.add((head, next_head))
        # The tail stays in place only when its owner eats on this move.
        occupied.update(worm.body if next_head == food else worm.body[:-1])

    if not occupied.isdisjoint(next_heads):
        return False

    for worm, next_head in zip(worms, next_heads):
        if worm.pending:
            worm.direction = worm.pending.popleft()
        if next_head == food:
            worm.fruits_eaten += 1
        else:
            worm.body.pop()
        worm.body.insert(0, next_head)
    return True


def choose_food_position(worms, columns, rows):
    occupied = {cell for worm in worms for cell in worm.body}
    free_cells = [
        (column, row)
        for row in range(rows)
        for column in range(columns)
        if (column, row) not in occupied
    ]
    return choice(free_cells) if free_cells else None
