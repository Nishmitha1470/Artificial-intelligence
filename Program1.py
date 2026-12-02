import math

HUMAN = 'X'
COMP = 'O'
EMPTY = '_'

def create_board():
    return [[EMPTY for _ in range(3)] for _ in range(3)]

def print_board(board):
    for row in board:
        print(" ".join(row))
    print()

def check_winner(board, player):
    for i in range(3):
        if all(board[i][j] == player for j in range(3)):
            return True
        if all(board[j][i] == player for j in range(3)):
            return True
    if all(board[i][i] == player for i in range(3)):
        return True
    if all(board[i][2 - i] == player for i in range(3)):
        return True
    return False

def is_full(board):
    return all(board[i][j] != EMPTY for i in range(3) for j in range(3))

def get_actions(board):
    actions = []
    for i in range(3):
        for j in range(3):
            if board[i][j] == EMPTY:
                actions.append((i, j))
    return actions

def utility(board):
    if check_winner(board, COMP):
        return 1
    if check_winner(board, HUMAN):
        return -1
    return 0

def terminal_test(board):
    return check_winner(board, COMP) or check_winner(board, HUMAN) or is_full(board)

def max_value(board):
    if terminal_test(board):
        return utility(board)
    v = -math.inf
    for r, c in get_actions(board):
        board[r][c] = COMP
        v = max(v, min_value(board))
        board[r][c] = EMPTY
    return v

def min_value(board):
    if terminal_test(board):
        return utility(board)
    v = math.inf
    for r, c in get_actions(board):
        board[r][c] = HUMAN
        v = min(v, max_value(board))
        board[r][c] = EMPTY
    return v

def minimax_decision(board):
    best_val = -math.inf
    best_move = None
    for r, c in get_actions(board):
        board[r][c] = COMP
        move_val = min_value(board)
        board[r][c] = EMPTY
        if move_val > best_val:
            best_val = move_val
            best_move = (r, c)
    return best_move

def play_game():
    board = create_board()
    while True:
        while True:
            try:
                move = input("Enter row and column: ").split()
                r, c = int(move[0]) - 1, int(move[1]) - 1
                if 0 <= r < 3 and 0 <= c < 3 and board[r][c] == EMPTY:
                    board[r][c] = HUMAN
                    break
            except (ValueError, IndexError):
                pass
        
        print_board(board)
        if check_winner(board, HUMAN):
            print("Human Player Wins")
            break
        if is_full(board):
            print("Game Draw")
            break

        comp_move = minimax_decision(board)
        if comp_move:
            board[comp_move[0]][comp_move[1]] = COMP
            
        print_board(board)
        if check_winner(board, COMP):
            print("Computer Wins")
            break
        if is_full(board):
            print("Game Draw")
            break

if __name__ == "__main__":
    play_game()
