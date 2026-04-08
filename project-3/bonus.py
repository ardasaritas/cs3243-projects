from typing import Tuple, Dict, List, Literal, Optional, FrozenSet
from dataclasses import dataclass, field

Move = Tuple[Tuple[int, int], Tuple[int, int]]

PIECE_VALS = {"King": 3243, "Rook": 9, "Bishop": 5, "Knight": 3, "Squire": 2, "Combatant": 2}
WIN = float('inf')
ROOK = [(1, 0), (-1, 0), (0, 1), (0, -1)]
BISHOP = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
KNIGHT = [(2, 1), (1, 2), (-2, 1), (-1, 2), (2, -1), (1, -2), (-2, -1), (-1, -2)]
SQUIRE = [(2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (1, -1), (-1, 1), (-1, -1)]
KING = ROOK + BISHOP
ORTHOGONAL = ROOK
DIAGONAL = BISHOP

NEG_INF = float("-inf")
POS_INF = float("inf")

@dataclass(frozen=True, slots=True)
class Piece:
    name: str
    color: str
    row: int
    col: int

@dataclass(frozen=True)
class State:
    pieces_set: FrozenSet[Piece]
    turn: str
    piece_map: Dict[Tuple[int, int], Piece]

    @staticmethod
    def from_gameboard(gameboard: list, turn: str) -> "State": 
        pieces = [Piece(name, color, pos[0], pos[1]) for (name, color, pos) in gameboard] 
        piece_map = {(p.row, p.col): p for p in pieces}
        pieces_set = frozenset(pieces)
        return State(pieces_set, turn, piece_map)

MEMOIZATION: Dict[Tuple[FrozenSet[Piece], str, bool, int], float] = {}

def in_bounds(r: int, c: int) -> bool: 
    return 0 <= r < 8 and 0 <= c < 8

def get_piece_at(state: State, r: int, c: int) -> Optional[Piece]: 
    return state.piece_map.get((r, c))

def is_empty(state: State, r: int, c: int) -> bool: 
    return (r, c) not in state.piece_map

def is_enemy(piece: Piece, color: str) -> bool: 
    return piece is not None and piece.color != color

def gen_dir_moves(state: State, piece: Piece, directions: list[tuple[int,int]], max_steps: int) -> list[Move]:
    moves = []
    r0, c0 = piece.row, piece.col

    for dr, dc in directions:
        for step in range(1, max_steps + 1):
            r, c = r0 + dr * step, c0 + dc * step
            if not in_bounds(r, c):
                break

            target = get_piece_at(state, r, c)

            if target is None:
                moves.append(((r0, c0), (r, c)))
            elif target.color != piece.color:
                moves.append(((r0, c0), (r, c)))
                break
            else: 
                break
            
    return moves

def gen_leap_moves(state: State, piece: Piece, directions: list[tuple[int,int]]) -> List[Move]: 
    moves: List[Move] = []
    r_initial, c_initial = piece.row, piece.col

    for dr, dc in directions: 
        r, c = r_initial + dr, c_initial + dc

        if not in_bounds(r, c): 
            continue

        target = get_piece_at(state, r, c)

        if target is None or target.color != piece.color: 
            moves.append(((r_initial, c_initial), (r, c)))
    return moves

def gen_combatant_moves(state: State, piece: Piece) -> List[Move]:
    moves: List[Move] = []
    r_initial, c_initial = piece.row, piece.col

    for dr, dc in ORTHOGONAL:
        r, c = r_initial + dr, c_initial + dc
        if not in_bounds(r, c):
            continue

        if is_empty(state, r, c):
            moves.append(((r_initial, c_initial), (r, c)))

    for dr, dc in DIAGONAL:
        r, c = r_initial + dr, c_initial + dc
        if not in_bounds(r, c):
            continue

        target = get_piece_at(state, r, c)

        if target is not None and target.color != piece.color:
            moves.append(((r_initial, c_initial), (r, c)))

    return moves

def generate_all_moves(state: State, color: str) -> List[Move]: 
    moves: List[Move] = []

    for piece in state.pieces_set: 
        if piece.color != color: 
            continue

        match piece.name: 
            case "King": piece_moves = gen_dir_moves(state, piece, KING, max_steps=1)
            case "Rook": piece_moves = gen_dir_moves(state, piece, ROOK, max_steps=7)
            case "Bishop": piece_moves = gen_dir_moves(state, piece, BISHOP, max_steps=7)
            case "Knight": piece_moves = gen_leap_moves(state, piece, KNIGHT)
            case "Squire": piece_moves = gen_leap_moves(state, piece, SQUIRE)
            case "Combatant": piece_moves = gen_combatant_moves(state, piece)
            case _: piece_moves = []

        moves.extend(piece_moves)

    return moves

def apply_move(state: State, move: Move) -> State: 
    (r1, c1), (r2, c2) = move
    piece = get_piece_at(state, r1, c1)
    
    if piece is None: 
        return state
    
    new_state = []
    for p in state.pieces_set: 
        if p.row == r1 and p.col == c1: 
            new_state.append(Piece(p.name, p.color, r2, c2))
        elif p.row == r2 and p.col == c2:
            continue
        else: 
            new_state.append(p)

    next_turn = "black" if state.turn == "white" else "white"
    new_pieces_set = frozenset(new_state)
    new_piece_map = {(p.row, p.col): p for p in new_pieces_set}
    return State(new_pieces_set, next_turn, new_piece_map)

def is_terminal(state: State) -> tuple[bool, Optional[int]]:
    white_king = False
    black_king = False
    non_king_count = 0

    for p in state.pieces_set:
        if p.name == "King":
            if p.color == "white":
                white_king = True
            else:
                black_king = True
        else:
            non_king_count += 1

    if not black_king:
        return True, WIN
    
    if not white_king:
        return True, -WIN
    
    if non_king_count == 0:
        return True, 0
    
    return False, None

def eval(state: State) -> int: 
    total_value = 0
    for p in state.pieces_set: 
        value = PIECE_VALS.get(p.name, 0)
        if p.color == "white": 
            total_value += value
        else: 
            total_value -= value
    
    return total_value 

def move_priority(state: State, move: Move) -> int:
    (_, _), (r2, c2) = move
    target = get_piece_at(state, r2, c2)

    if target is None:
        return 100
    if target.name == "King":
        return 0
    return 10 - PIECE_VALS.get(target.name, 0)

def order_moves(state: State, moves: List[Move]) -> List[Move]:
    return sorted(moves, key=lambda m: move_priority(state, m))

def studentAgent(gameboard : List[Tuple[str, str, Tuple[int, int]]]) -> Tuple[Tuple[int, int], Tuple[int, int]]:
    """
    Calculate the best move for the 'white' player given the current game board using alpha-beta pruning.
    Args:
        board: List of all chess piece positions on the board.
               List[(piece: string, color: string, pos: Tuple(int, int)), ...]
               Example: [    ('King','white',(7, 0)),
                            ('King','black',(0, 7)),
                            ('Knight','white',(3, 4)) ]
    Returns:
        best_move: Tuple(pos1: Tuple(int, int), pos2: Tuple(int, int))
    """
    MEMOIZATION.clear()

    state = State.from_gameboard(gameboard, turn="white")
    legal_moves = generate_all_moves(state, "white")

    best_move = None
    best_value = NEG_INF
    
    for move in order_moves(state, legal_moves): 
        child = apply_move(state, move)
        value = ab(child, depth = 5, alpha = NEG_INF, beta = POS_INF, maximizing_player=False)
        if value > best_value: 
            best_value = value
            best_move = move
        if best_value == WIN:
            break
    return best_move
    

def get_legal_moves(gameboard : List[Tuple[str, str, Tuple[int, int]]], color : Literal['white', 'black']):
    state = State.from_gameboard(gameboard, turn=color)
    return generate_all_moves(state, color)

def ab(state: State, depth: int, alpha: float, beta: float, maximizing_player: bool) -> float:
    key = (state.pieces_set, state.turn, maximizing_player, depth)
    if key in MEMOIZATION:
        return MEMOIZATION[key]

    terminal, terminal_value = is_terminal(state)

    if terminal:
        MEMOIZATION[key] = terminal_value
        return terminal_value
    
    if depth == 0: 
        MEMOIZATION[key] = eval(state)
        return MEMOIZATION[key]
    
    if maximizing_player: 
        moves = generate_all_moves(state, "white")
        if not moves: 
            MEMOIZATION[key] = eval(state)
            return MEMOIZATION[key]
        moves = order_moves(state, moves)

        max_eval = NEG_INF
        for move in moves: 
            child = apply_move(state, move)
            eval_value = ab(child, depth - 1, alpha, beta, False)
            max_eval = max(max_eval, eval_value)
            alpha = max(alpha, eval_value)
            if beta <= alpha: 
                break
        
        MEMOIZATION[key] = max_eval
        return max_eval
    
    else:
        moves = generate_all_moves(state, "black")
        if not moves: 
            MEMOIZATION[key] = eval(state)
            return MEMOIZATION[key]
        moves = order_moves(state, moves)

        min_eval = POS_INF
        for move in moves: 
            child = apply_move(state, move)
            eval_value = ab(child, depth - 1, alpha, beta, True)
            min_eval = min(min_eval, eval_value)
            beta = min(beta, eval_value)
            if beta <= alpha: 
                break
        
        MEMOIZATION[key] = min_eval
        return min_eval