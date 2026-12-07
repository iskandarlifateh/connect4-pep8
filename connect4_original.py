import math
import random

ROWS = 6
COLS = 7
PLAYER = 1
AI = 2
EMPTY = 0


def create_board():
  return [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]


def drop_piece(board, row, col, piece):
  board[row][col] = piece


def is_valid_location(board, col):
  return board[0][col] == EMPTY


def get_next_open_row(board, col):
  for r in range(ROWS - 1, -1, -1):
    if board[r][col] == EMPTY:
      return r
  return -1


def winning_move(board, piece):
  for r in range(ROWS):
    for c in range(COLS - 3):
      if (
          board[r][c] == piece
          and board[r][c + 1] == piece
          and board[r][c + 2] == piece
          and board[r][c + 3] == piece
      ):
        return True

  for r in range(ROWS - 3):
    for c in range(COLS):
      if (
          board[r][c] == piece
          and board[r + 1][c] == piece
          and board[r + 2][c] == piece
          and board[r + 3][c] == piece
      ):
        return True

  for r in range(ROWS - 3):
    for c in range(COLS - 3):
      if (
          board[r][c] == piece
          and board[r + 1][c + 1] == piece
          and board[r + 2][c + 2] == piece
          and board[r + 3][c + 3] == piece
      ):
        return True

  for r in range(3, ROWS):
    for c in range(COLS - 3):
      if (
          board[r][c] == piece
          and board[r - 1][c + 1] == piece
          and board[r - 2][c + 2] == piece
          and board[r - 3][c + 3] == piece
      ):
        return True

  return False


def check_win_from(board, row, col, piece):
  directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
  for dr, dc in directions:
    count = 1
    r, c = row + dr, col + dc
    while 0 <= r < ROWS and 0 <= c < COLS and board[r][c] == piece:
      count += 1
      r += dr
      c += dc

    r, c = row - dr, col - dc
    while 0 <= r < ROWS and 0 <= c < COLS and board[r][c] == piece:
      count += 1
      r -= dr
      c -= dc

    if count >= 4:
      return True
  return False


def is_board_full(board):
  return all(board[0][c] != EMPTY for c in range(COLS))


def evaluate_window(window, piece):
  score = 0
  opp_piece = PLAYER if piece == AI else AI

  if window.count(piece) == 4:
    score += 100
  elif window.count(piece) == 3 and window.count(EMPTY) == 1:
    score += 5
  elif window.count(piece) == 2 and window.count(EMPTY) == 2:
    score += 2

  if window.count(opp_piece) == 3 and window.count(EMPTY) == 1:
    score -= 4

  return score


def score_position(board, piece):
  score = 0

  center_array = [board[r][COLS // 2] for r in range(ROWS)]
  center_count = center_array.count(piece)
  score += center_count * 3

  for r in range(ROWS):
    row_array = board[r]
    for c in range(COLS - 3):
      window = row_array[c : c + 4]
      score += evaluate_window(window, piece)

  for c in range(COLS):
    col_array = [board[r][c] for r in range(ROWS)]
    for r in range(ROWS - 3):
      window = col_array[r : r + 4]
      score += evaluate_window(window, piece)

  for r in range(ROWS - 3):
    for c in range(COLS - 3):
      window = [board[r + i][c + i] for i in range(4)]
      score += evaluate_window(window, piece)

  for r in range(3, ROWS):
    for c in range(COLS - 3):
      window = [board[r - i][c + i] for i in range(4)]
      score += evaluate_window(window, piece)

  return score


def get_valid_locations(board):
  return [c for c in range(COLS) if is_valid_location(board, c)]


def minimax(board, depth, alpha, beta, maximizing_player):
  valid_locations = get_valid_locations(board)
  is_terminal = (
      winning_move(board, PLAYER)
      or winning_move(board, AI)
      or len(valid_locations) == 0
  )

  if depth == 0 or is_terminal:
    if is_terminal:
      if winning_move(board, AI):
        return (None, 100000 + depth)
      elif winning_move(board, PLAYER):
        return (None, -100000 - depth)
      else:
        return (None, 0)
    else:
      return (None, score_position(board, AI))

  ordered_cols = [3, 2, 4, 1, 5, 0, 6]
  valid_locations = [c for c in ordered_cols if c in valid_locations]

  if maximizing_player:
    value = -math.inf
    best_col = random.choice(valid_locations) if valid_locations else None
    for col in valid_locations:
      row = get_next_open_row(board, col)
      temp_board = [row_[:] for row_ in board]
      drop_piece(temp_board, row, col, AI)
      new_score = minimax(temp_board, depth - 1, alpha, beta, False)[1]
      if new_score > value:
        value = new_score
        best_col = col
      alpha = max(alpha, value)
      if alpha >= beta:
        break
    return best_col, value
  else:
    value = math.inf
    best_col = random.choice(valid_locations) if valid_locations else None
    for col in valid_locations:
      row = get_next_open_row(board, col)
      temp_board = [row_[:] for row_ in board]
      drop_piece(temp_board, row, col, PLAYER)
      new_score = minimax(temp_board, depth - 1, alpha, beta, True)[1]
      if new_score < value:
        value = new_score
        best_col = col
      beta = min(beta, value)
      if alpha >= beta:
        break
    return best_col, value


def ai_move(board, level):
  valid_locations = get_valid_locations(board)
  if not valid_locations:
    return None

  if level == 1:
    return random.choice(valid_locations)

  elif level == 2:
    for col in valid_locations:
      row = get_next_open_row(board, col)
      temp_board = [r[:] for r in board]
      drop_piece(temp_board, row, col, AI)
      if winning_move(temp_board, AI):
        return col

    for col in valid_locations:
      row = get_next_open_row(board, col)
      temp_board = [r[:] for r in board]
      drop_piece(temp_board, row, col, PLAYER)
      if winning_move(temp_board, PLAYER):
        return col

    center_col = COLS // 2
    if center_col in valid_locations:
      return center_col
    return random.choice(valid_locations)

  elif level == 3:
    col, _ = minimax(board, 4, -math.inf, math.inf, True)
    return col if col is not None else random.choice(valid_locations)


def print_board(board):
  print("\n 0  1  2  3  4  5  6")
  print("-" * 21)
  for r in range(ROWS):
    row_str = ""
    for c in range(COLS):
      val = board[r][c]
      if val == EMPTY:
        char = "."
      elif val == PLAYER:
        char = "X"
      else:
        char = "O"
      row_str += f" {char} "
    print(row_str)
  print("-" * 21)


def main():
  board = create_board()
  game_over = False

  print("Connect 4 Oyununa Xoş Gəlmisiniz!")
  print("1. İnsan - İnsan")
  print("2. İnsan - Kompüter")
  mode = input("Rejimi seçin (1 və ya 2): ").strip()

  ai_level = 1
  if mode == "2":
    print("Səviyyələr: 1 - Asan, 2 - Orta, 3 - Çətin")
    ai_level = int(input("Kompüter səviyyəsini seçin (1, 2, 3): ").strip())

  turn = 0
  print_board(board)

  while not game_over:
    if turn == 0:
      try:
        col = int(input("Oyunçu 1 (X) - Sütun seçin (0-6): "))
        if col < 0 or col >= COLS:
          print("Yanlış sütun! 0 ilə 6 arasında daxil edin.")
          continue
        if not is_valid_location(board, col):
          print("Bu sütun doludur! Başqa seçin.")
          continue

        row = get_next_open_row(board, col)
        drop_piece(board, row, col, PLAYER)
        print_board(board)

        if check_win_from(board, row, col, PLAYER):
          print("Təbriklər! Oyunçu 1 (X) qalib gəldi!")
          game_over = True
          break
      except ValueError:
        print("Zəhmət olmasa rəqəm daxil edin.")
        continue
    else:
      if mode == "2":
        print(f"Kompüter (Səviyyə {ai_level}) düşünür...")
        col = ai_move(board, ai_level)
      else:
        try:
          col = int(input("Oyunçu 2 (O) - Sütun seçin (0-6): "))
          if col < 0 or col >= COLS:
            print("Yanlış sütun!")
            continue
          if not is_valid_location(board, col):
            print("Sütun doludur!")
            continue
        except ValueError:
          continue

      row = get_next_open_row(board, col)
      piece = AI if mode == "2" else PLAYER
      drop_piece(board, row, col, piece)
      print_board(board)

      symbol = "O"
      if check_win_from(board, row, col, piece):
        if mode == "2":
          print(f"Kompüter ({symbol}) qalib gəldi!")
        else:
          print("Oyunçu 2 (O) qalib gəldi!")
        game_over = True
        break

    if is_board_full(board):
      print("Oyun heç-heçə bitdi!")
      game_over = True
      break

    turn = 1 - turn


if __name__ == "__main__":
  main()