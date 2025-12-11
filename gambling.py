import tkinter as tk
import copy
import random
import pickle
import os

# ------------------------------
# PIECE LOGIC
# ------------------------------

class Piece:
    def __init__(self, color, kind):
        self.color = color   # "white" or "black"
        self.kind = kind     # "K", "Q", "R", "B", "N", "P"

    def symbol(self):
        return self.kind.upper() if self.color == "white" else self.kind.lower()


# ------------------------------
# CHESS ENGINE (LEGAL MOVES)
# ------------------------------

class ChessGame:
    def __init__(self):
        self.board = self.initial_board()
        self.turn = "white"
        self.selected = None
        self.ai_learning = self.load_ai_memory()

    def initial_board(self):
        # 8x8 board
        B = [[None]*8 for _ in range(8)]

        # Pawns
        for i in range(8):
            B[1][i] = Piece("black", "P")
            B[6][i] = Piece("white", "P")

        # Rooks
        B[0][0] = B[0][7] = Piece("black", "R")
        B[7][0] = B[7][7] = Piece("white", "R")

        # Knights
        B[0][1] = B[0][6] = Piece("black", "N")
        B[7][1] = B[7][6] = Piece("white", "N")

        # Bishops
        B[0][2] = B[0][5] = Piece("black", "B")
        B[7][2] = B[7][5] = Piece("white", "B")

        # Queens
        B[0][3] = Piece("black", "Q")
        B[7][3] = Piece("white", "Q")

        # Kings
        B[0][4] = Piece("black", "K")
        B[7][4] = Piece("white", "K")

        return B

    # ------------------------------
    # MOVE GENERATION
    # ------------------------------

    def in_bounds(self, r, c):
        return 0 <= r < 8 and 0 <= c < 8

    def get_moves(self, r, c):
        piece = self.board[r][c]
        if piece is None:
            return []

        moves = []
        color = piece.color
        kind = piece.kind

        directions = {
            "N": [(-2, -1), (-2, 1), (2, -1), (2, 1), (1, 2), (-1, 2), (1, -2), (-1, -2)],
            "B": [(-1, -1), (-1, 1), (1, -1), (1, 1)],
            "R": [(-1, 0), (1, 0), (0, -1), (0, 1)],
            "Q": [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)],
            "K": [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
        }

        if kind == "P":
            step = -1 if color == "white" else 1

            # Forward
            if self.in_bounds(r + step, c) and self.board[r + step][c] is None:
                moves.append((r + step, c))

            # Captures
            for dc in [-1, 1]:
                nr, nc = r + step, c + dc
                if self.in_bounds(nr, nc):
                    if self.board[nr][nc] and self.board[nr][nc].color != color:
                        moves.append((nr, nc))

            return moves

        if kind == "N":
            for dr, dc in directions["N"]:
                nr, nc = r + dr, c + dc
                if self.in_bounds(nr, nc):
                    if self.board[nr][nc] is None or self.board[nr][nc].color != color:
                        moves.append((nr, nc))
            return moves

        # Sliding pieces: B, R, Q
        if kind in ["B", "R", "Q"]:
            dirs = directions[kind]
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                while self.in_bounds(nr, nc):
                    if self.board[nr][nc] is None:
                        moves.append((nr, nc))
                    else:
                        if self.board[nr][nc].color != color:
                            moves.append((nr, nc))
                        break
                    nr += dr
                    nc += dc
            return moves

        if kind == "K":
            for dr, dc in directions["K"]:
                nr, nc = r + dr, c + dc
                if self.in_bounds(nr, nc):
                    if self.board[nr][nc] is None or self.board[nr][nc].color != color:
                        moves.append((nr, nc))
            return moves

        return moves

    def move_piece(self, r1, c1, r2, c2):
        piece = self.board[r1][c1]
        self.board[r2][c2] = piece
        self.board[r1][c1] = None

    # ------------------------------
    # AI MEMORY (ADAPTIVE)
    # ------------------------------

    def load_ai_memory(self):
        if os.path.exists("ai_memory.pkl"):
            with open("ai_memory.pkl", "rb") as f:
                return pickle.load(f)
        return {"openings": {}, "player_moves": {}}

    def save_ai_memory(self):
        with open("ai_memory.pkl", "wb") as f:
            pickle.dump(self.ai_learning, f)

    def record_player_move(self, move):
        piece = move["piece"].kind
        self.ai_learning["player_moves"][piece] = self.ai_learning["player_moves"].get(piece, 0) + 1
        self.save_ai_memory()

    # ------------------------------
    # AI THAT LEARNS
    # ------------------------------

    def ai_move(self):
        # Collect all AI legal moves
        moves = []
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p and p.color == "black":
                    for (nr, nc) in self.get_moves(r, c):
                        moves.append((r, c, nr, nc, p))

        if not moves:
            return

        # AI prefers capturing player's most-used piece types
        player_pref = sorted(self.ai_learning["player_moves"].items(), key=lambda x: -x[1])
        if player_pref:
            favorite = player_pref[0][0]  # piece kind player uses most

            # Filter moves that attack that piece kind
            targeted = [
                m for m in moves
                if self.board[m[2]][m[3]] and self.board[m[2]][m[3]].kind == favorite
            ]
            if targeted:
                r, c, nr, nc, p = random.choice(targeted)
                self.move_piece(r, c, nr, nc)
                return

        # Otherwise random legal move
        r, c, nr, nc, p = random.choice(moves)
        self.move_piece(r, c, nr, nc)


# ------------------------------
# GUI
# ------------------------------

class ChessGUI:
    def __init__(self, root):
        self.root = root
        self.game = ChessGame()

        self.canvas = tk.Canvas(root, width=480, height=480)
        self.canvas.pack()

        self.canvas.bind("<Button-1>", self.click)

        self.draw_board()

    def draw_board(self):
        self.canvas.delete("all")

        for r in range(8):
            for c in range(8):
                color = "#EEE" if (r + c) % 2 == 0 else "#555"
                self.canvas.create_rectangle(c*60, r*60, (c+1)*60, (r+1)*60, fill=color)

                p = self.game.board[r][c]
                if p:
                    self.canvas.create_text(
                        c*60+30, r*60+30,
                        text=p.symbol(),
                        font=("Arial", 28),
                        fill="black" if p.color == "white" else "white"
                    )

    def click(self, event):
        r = event.y // 60
        c = event.x // 60

        if self.game.turn != "white":
            return

        if self.game.selected:
            r1, c1 = self.game.selected
            moves = self.game.get_moves(r1, c1)

            if (r, c) in moves:
                piece = self.game.board[r1][c1]
                self.game.record_player_move({"piece": piece})
                self.game.move_piece(r1, c1, r, c)

                self.game.turn = "black"
                self.draw_board()

                # AI moves
                self.game.ai_move()
                self.game.turn = "white"

            self.game.selected = None
        else:
            p = self.game.board[r][c]
            if p and p.color == "white":
                self.game.selected = (r, c)

        self.draw_board()


root = tk.Tk()
root.title("Adaptive Chess AI - Tkinter")
ChessGUI(root)
root.mainloop()
