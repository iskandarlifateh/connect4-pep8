"""Connect 4 in the terminal.

Two modes are available: human versus human, and human versus computer.
The computer has three levels: random (1), rule based (2) and
minimax with alpha-beta pruning (3).
"""

import math
import random
from typing import Iterator, Optional

Board = list[list[int]]

ROWS = 6
COLUMNS = 7
WIN_LENGTH = 4
CENTER_COLUMN = COLUMNS // 2

EMPTY = 0
PLAYER_ONE = 1
PLAYER_TWO = 2
SYMBOLS = {EMPTY: ".", PLAYER_ONE: "X", PLAYER_TWO: "O"}

# Each pair is (row_step, column_step): horizontal, vertical, two diagonals.
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (-1, 1))

LEVEL_RANDOM = 1
LEVEL_RULES = 2
LEVEL_MINIMAX = 3
MINIMAX_DEPTH = 4

# Columns closest to the centre are tried first, which improves pruning.
SEARCH_ORDER = sorted(range(COLUMNS), key=lambda col: abs(col - CENTER_COLUMN))

WIN_SCORE = 100000
FOUR_SCORE = 100
THREE_SCORE = 5
TWO_SCORE = 2
BLOCK_PENALTY = 4
CENTER_SCORE = 3


def create_board() -> Board:
    """Return a new empty board."""
    return [[EMPTY] * COLUMNS for _ in range(ROWS)]


def copy_board(board: Board) -> Board:
    """Return an independent copy of the board."""
    return [row[:] for row in board]


def is_valid_move(board: Board, column: int) -> bool:
    """Return True if the column is on the board and not full."""
    return 0 <= column < COLUMNS and board[0][column] == EMPTY


def get_valid_columns(board: Board) -> list[int]:
    """Return every column that still has space, left to right."""
    return [col for col in range(COLUMNS) if is_valid_move(board, col)]


def get_next_open_row(board: Board, column: int) -> int:
    """Return the lowest empty row in the column, or -1 if it is full."""
    # Count from the bottom because pieces fall down.
    for row in range(ROWS - 1, -1, -1):
        if board[row][column] == EMPTY:
            return row
    return -1


def drop_piece(board: Board, row: int, column: int, piece: int) -> None:
    """Put the piece at the given position."""
    board[row][column] = piece


def board_after_move(board: Board, column: int, piece: int) -> Board:
    """Return a copy of the board with the piece dropped in the column."""
    new_board = copy_board(board)
    row = get_next_open_row(new_board, column)
    drop_piece(new_board, row, column, piece)
    return new_board


def is_board_full(board: Board) -> bool:
    """Return True if no column has space left."""
    return not get_valid_columns(board)


def is_inside(row: int, column: int) -> bool:
    """Return True if the position is on the board."""
    return 0 <= row < ROWS and 0 <= column < COLUMNS


def get_line(
    row: int, column: int, row_step: int, column_step: int
) -> Optional[list[tuple[int, int]]]:
    """Return WIN_LENGTH positions in a direction, or None if off board."""
    positions = [
        (row + i * row_step, column + i * column_step)
        for i in range(WIN_LENGTH)
    ]
    if all(is_inside(r, c) for r, c in positions):
        return positions
    return None


def get_windows(board: Board) -> Iterator[list[int]]:
    """Yield every group of WIN_LENGTH consecutive cells on the board."""
    for row in range(ROWS):
        for column in range(COLUMNS):
            for row_step, column_step in DIRECTIONS:
                line = get_line(row, column, row_step, column_step)
                if line is not None:
                    yield [board[r][c] for r, c in line]


def winning_move(board: Board, piece: int) -> bool:
    """Return True if the piece has WIN_LENGTH in a row anywhere."""
    return any(
        all(cell == piece for cell in window)
        for window in get_windows(board)
    )


def count_in_direction(
    board: Board, row: int, column: int, step: tuple[int, int], piece: int
) -> int:
    """Count matching pieces next to a cell, moving in one direction."""
    row_step, column_step = step
    count = 0
    row, column = row + row_step, column + column_step
    while is_inside(row, column) and board[row][column] == piece:
        count += 1
        row += row_step
        column += column_step
    return count


def check_win_from(board: Board, row: int, column: int, piece: int) -> bool:
    """Return True if the piece just placed at (row, column) wins."""
    for row_step, column_step in DIRECTIONS:
        forward = count_in_direction(
            board, row, column, (row_step, column_step), piece
        )
        backward = count_in_direction(
            board, row, column, (-row_step, -column_step), piece
        )
        if 1 + forward + backward >= WIN_LENGTH:
            return True
    return False


def evaluate_window(window: list[int], piece: int) -> int:
    """Score one window of cells from the point of view of the piece."""
    opponent = PLAYER_ONE if piece == PLAYER_TWO else PLAYER_TWO
    mine = window.count(piece)
    empty = window.count(EMPTY)
    score = 0

    if mine == WIN_LENGTH:
        score += FOUR_SCORE
    elif mine == 3 and empty == 1:
        score += THREE_SCORE
    elif mine == 2 and empty == 2:
        score += TWO_SCORE

    if window.count(opponent) == 3 and empty == 1:
        score -= BLOCK_PENALTY
    return score


def score_position(board: Board, piece: int) -> int:
    """Return a heuristic score of the whole board for the piece."""
    center_cells = [board[row][CENTER_COLUMN] for row in range(ROWS)]
    score = center_cells.count(piece) * CENTER_SCORE
    for window in get_windows(board):
        score += evaluate_window(window, piece)
    return score


def evaluate_leaf(board: Board, depth: int) -> Optional[int]:
    """Return the computer's score if the search must stop, else None."""
    if winning_move(board, PLAYER_TWO):
        return WIN_SCORE + depth
    if winning_move(board, PLAYER_ONE):
        return -WIN_SCORE - depth
    if is_board_full(board):
        return 0
    if depth == 0:
        return score_position(board, PLAYER_TWO)
    return None


def is_better(score: float, best: float, maximizing: bool) -> bool:
    """Return True if score beats the best so far for this player."""
    return score > best if maximizing else score < best


def minimax(
    board: Board, depth: int, alpha: float, beta: float, maximizing: bool
) -> tuple[Optional[int], float]:
    """Return (best_column, score) using minimax with alpha-beta pruning.

    The computer (PLAYER_TWO) is the maximizing player.
    """
    leaf_score = evaluate_leaf(board, depth)
    if leaf_score is not None:
        return None, leaf_score

    piece = PLAYER_TWO if maximizing else PLAYER_ONE
    columns = [c for c in SEARCH_ORDER if is_valid_move(board, c)]
    best_column = random.choice(columns)
    value = -math.inf if maximizing else math.inf

    for column in columns:
        child = board_after_move(board, column, piece)
        score = minimax(child, depth - 1, alpha, beta, not maximizing)[1]
        if is_better(score, value, maximizing):
            value, best_column = score, column
        if maximizing:
            alpha = max(alpha, value)
        else:
            beta = min(beta, value)
        if alpha >= beta:
            break
    return best_column, value


def find_winning_column(board: Board, piece: int) -> Optional[int]:
    """Return a column where the piece wins immediately, if one exists."""
    for column in get_valid_columns(board):
        if winning_move(board_after_move(board, column, piece), piece):
            return column
    return None


def rule_based_move(board: Board) -> int:
    """Win if possible, else block, else prefer the centre column."""
    for piece in (PLAYER_TWO, PLAYER_ONE):
        column = find_winning_column(board, piece)
        if column is not None:
            return column
    if is_valid_move(board, CENTER_COLUMN):
        return CENTER_COLUMN
    return random.choice(get_valid_columns(board))


def ai_move(board: Board, level: int) -> Optional[int]:
    """Return the computer's chosen column for the given level."""
    valid_columns = get_valid_columns(board)
    if not valid_columns:
        return None
    if level == LEVEL_RANDOM:
        return random.choice(valid_columns)
    if level == LEVEL_RULES:
        return rule_based_move(board)
    column, _ = minimax(board, MINIMAX_DEPTH, -math.inf, math.inf, True)
    return column if column is not None else random.choice(valid_columns)


def print_board(board: Board) -> None:
    """Print the board with column numbers on top."""
    print("\n" + " ".join(f" {col}" for col in range(COLUMNS)))
    print("-" * (COLUMNS * 3))
    for row in board:
        print("".join(f" {SYMBOLS[cell]} " for cell in row))
    print("-" * (COLUMNS * 3))


def read_int(prompt: str) -> Optional[int]:
    """Return the number typed by the user, or None if it is not a number."""
    try:
        return int(input(prompt).strip())
    except ValueError:
        return None


def get_player_move(board: Board, player: int) -> int:
    """Ask the player for a column until a valid one is entered."""
    prompt = (
        f"Oyunçu {player} ({SYMBOLS[player]}) - "
        f"Sütun seçin (0-{COLUMNS - 1}): "
    )
    while True:
        column = read_int(prompt)
        if column is None:
            print("Zəhmət olmasa rəqəm daxil edin.")
        elif not 0 <= column < COLUMNS:
            print(f"Yanlış sütun! 0 ilə {COLUMNS - 1} arasında daxil edin.")
        elif not is_valid_move(board, column):
            print("Bu sütun doludur! Başqa seçin.")
        else:
            return column


def choose_mode() -> bool:
    """Ask for the game mode and return True if playing the computer."""
    print("1. İnsan - İnsan")
    print("2. İnsan - Kompüter")
    while True:
        choice = input("Rejimi seçin (1 və ya 2): ").strip()
        if choice in ("1", "2"):
            return choice == "2"
        print("Zəhmət olmasa 1 və ya 2 daxil edin.")


def choose_ai_level() -> int:
    """Ask for the computer level until a valid one is entered."""
    print("Səviyyələr: 1 - Asan, 2 - Orta, 3 - Çətin")
    while True:
        level = read_int("Kompüter səviyyəsini seçin (1, 2, 3): ")
        if level in (LEVEL_RANDOM, LEVEL_RULES, LEVEL_MINIMAX):
            return level
        print("Zəhmət olmasa 1, 2 və ya 3 daxil edin.")


def announce_winner(player: int, vs_computer: bool) -> None:
    """Print the victory message for the player who just won."""
    symbol = SYMBOLS[player]
    if player == PLAYER_ONE:
        print(f"Təbriklər! Oyunçu 1 ({symbol}) qalib gəldi!")
    elif vs_computer:
        print(f"Kompüter ({symbol}) qalib gəldi!")
    else:
        print(f"Oyunçu 2 ({symbol}) qalib gəldi!")


def other_player(player: int) -> int:
    """Return the player whose turn comes next."""
    return PLAYER_TWO if player == PLAYER_ONE else PLAYER_ONE


def play_game(vs_computer: bool, ai_level: int) -> None:
    """Run one full game until someone wins or the board is full."""
    board = create_board()
    print_board(board)
    player = PLAYER_ONE

    while True:
        if vs_computer and player == PLAYER_TWO:
            print(f"Kompüter (Səviyyə {ai_level}) düşünür...")
            column = ai_move(board, ai_level)
        else:
            column = get_player_move(board, player)

        row = get_next_open_row(board, column)
        drop_piece(board, row, column, player)
        print_board(board)

        if check_win_from(board, row, column, player):
            announce_winner(player, vs_computer)
            return
        if is_board_full(board):
            print("Oyun heç-heçə bitdi!")
            return
        player = other_player(player)


def main() -> None:
    """Show the menu, then start the game."""
    print("Connect 4 Oyununa Xoş Gəlmisiniz!")
    vs_computer = choose_mode()
    ai_level = choose_ai_level() if vs_computer else LEVEL_RANDOM
    play_game(vs_computer, ai_level)


if __name__ == "__main__":
    main()
