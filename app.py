from flask import Flask, render_template, request, redirect, url_for, session
import random

app = Flask(__name__)
app.secret_key = "your_secret_key"

ROWS = 6
COLS = 7

def create_board():
    return [[" " for _ in range(COLS)] for _ in range(ROWS)]

def make_move(board, col, piece):
    for row in reversed(board):
        if row[col] == " ":
            row[col] = piece
            return True
    return False

def check_win(board, piece):
    # Horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c + i] == piece for i in range(4)):
                return True
    # Vertical
    for c in range(COLS):
        for r in range(ROWS - 3):
            if all(board[r + i][c] == piece for i in range(4)):
                return True
    # Diagonal /
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r - i][c + i] == piece for i in range(4)):
                return True
    # Diagonal \
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r + i][c + i] == piece for i in range(4)):
                return True
    return False

def get_valid_moves(board):
    return [c for c in range(COLS) if board[0][c] == " "]

def computer_move(board):
    valid_moves = get_valid_moves(board)
    return random.choice(valid_moves) if valid_moves else None

@app.route("/")
def index():
    if "board" not in session:
        session["board"] = create_board()
        session["message"] = ""
        session["game_over"] = False
    return render_template("index.html",
        board=session["board"],
        message=session.get("message", ""),
        game_over=session.get("game_over", False)
    )

@app.route("/move/<int:col>")
def move(col):
    if session.get("game_over", False):
        return redirect(url_for("index"))

    board = session["board"]
    if board[0][col] != " ":
        session["message"] = "Column is full. Choose another."
        return redirect(url_for("index"))

    make_move(board, col, "X")
    if check_win(board, "X"):
        session["message"] = "You win!"
        session["game_over"] = True
        session["board"] = board
        return redirect(url_for("index"))

    # Computer move
    comp_col = computer_move(board)
    if comp_col is not None:
        make_move(board, comp_col, "O")
        if check_win(board, "O"):
            session["message"] = "Computer wins!"
            session["game_over"] = True
            session["board"] = board
            return redirect(url_for("index"))

    if not get_valid_moves(board):
        session["message"] = "Draw!"
        session["game_over"] = True
        session["board"] = board
        return redirect(url_for("index"))

    session["board"] = board
    session["message"] = ""
    return redirect(url_for("index"))

@app.route("/reset")
def reset():
    session.pop("board", None)
    session.pop("message", None)
    session.pop("game_over", None)
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)