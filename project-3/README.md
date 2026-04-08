# Project 3: Game AI

Adversarial search agent for a chess-like game, playing as white.

## Pieces

| Piece | Movement |
|-------|----------|
| King | One step in any of 8 directions |
| Rook | Unlimited orthogonal slides |
| Bishop | Unlimited diagonal slides |
| Knight | L-shaped leap |
| Squire | 2-step orthogonal or 1-step diagonal leap |
| Combatant | Move orthogonally (empty squares only), capture diagonally |

## Implementations

**`vanilla.py`**: Alpha-beta pruning at depth 4. Move ordering prioritises captures, with king captures first.

**`bonus.py`**: Alpha-beta pruning at depth 5. Improved move ordering by captured piece value, plus a transposition table to avoid re-evaluating repeated positions.
