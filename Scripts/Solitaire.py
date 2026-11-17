from pathlib import Path

import random
import tkinter as tk
from tkinter import messagebox

# Klondike Solitaire (Draw 1) - Python standard library only.
# Run with: python solitaire.py

SUITS = ["♠", "♥", "♦", "♣"]
RED_SUITS = {"♥", "♦"}
RANKS = list(range(1, 14))
CARD_W, CARD_H = 76, 108
GAP_X, GAP_Y = 22, 28
TOP_Y, TABLEAU_Y = 28, 175
BG = "#176b4b"
CARD_BG = "#fffdf7"
BACK = "#244f9b"


class Solitaire:
    def __init__(self, root):
        self.root = root
        self.root.title("Solitaire - Klondike")
        self.root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=790, height=690, bg=BG,
                                highlightthickness=0)
        self.canvas.pack()
        self.new_game()

    def new_game(self):
        deck = [(s, r) for s in SUITS for r in RANKS]
        random.shuffle(deck)
        self.stock = deck[:]
        self.waste = []
        self.foundations = [[] for _ in range(4)]
        self.tableau = [[] for _ in range(7)]

        for col in range(7):
            for row in range(col + 1):
                suit, rank = self.stock.pop()
                self.tableau[col].append(
                    {"suit": suit, "rank": rank, "face_up": row == col}
                )
        self.selected = None
        self.moves = 0
        self.draw_count = 0
        self.render()

    @staticmethod
    def color(suit):
        return "#c62828" if suit in RED_SUITS else "#20252b"

    @staticmethod
    def rank_text(rank):
        return {1: "A", 11: "J", 12: "Q", 13: "K"}.get(rank, str(rank))

    def card_text(self, card):
        return f"{self.rank_text(card['rank'])}{card['suit']}"

    def render(self):
        c = self.canvas
        c.delete("all")
        c.create_text(18, 12, anchor="nw", text="SOLITAIRE",
                      fill="white", font=("Arial", 15, "bold"))
        c.create_text(770, 14, anchor="ne",
                      text=f"Moves: {self.moves}", fill="white",
                      font=("Arial", 11, "bold"))

        # Stock and waste
        self.draw_slot(22, TOP_Y, "stock")
        if self.stock:
            self.draw_card_back(22, TOP_Y)
        else:
            c.create_text(22 + CARD_W/2, TOP_Y + CARD_H/2, text="↻",
                          fill="white", font=("Arial", 25, "bold"))
        self.draw_slot(120, TOP_Y, "waste")
        if self.waste:
            self.draw_card(self.waste[-1], 120, TOP_Y,
                           selected=self.selected == ("waste", 0))

        # Foundations
        for i in range(4):
            x = 414 + i * 98
            self.draw_slot(x, TOP_Y, ("foundation", i))
            if self.foundations[i]:
                self.draw_card(self.foundations[i][-1], x, TOP_Y)
                if self.selected == ("foundation", i):
                    self.outline(x, TOP_Y)
            else:
                c.create_text(x + CARD_W/2, TOP_Y + CARD_H/2, text=SUITS[i],
                              fill="#d8eadf", font=("Arial", 22, "bold"))

        # Tableau columns
        for col, pile in enumerate(self.tableau):
            x = 22 + col * 108
            self.draw_slot(x, TABLEAU_Y, ("tableau", col))
            y = TABLEAU_Y
            for idx, card in enumerate(pile):
                self.draw_card(card, x, y,
                               selected=self.selected == ("tableau", col, idx))
                y += GAP_Y if card["face_up"] else 17

        c.create_text(22, 655, anchor="sw",
                      text="Click stock to draw • Click a card, then its destination to move • Double-click to send to foundation",
                      fill="white", font=("Arial", 9))
        c.create_text(770, 655, anchor="se", text="New Game",
                      fill="white", font=("Arial", 10, "bold"), tags="newgame")
        c.tag_bind("newgame", "<Button-1>", lambda e: self.new_game())

    def draw_slot(self, x, y, tag):
        self.canvas.create_rectangle(x, y, x + CARD_W, y + CARD_H,
                                     outline="#c4ddce", width=2,
                                     fill="#176b4b", tags=("slot", str(tag)))

    def outline(self, x, y):
        self.canvas.create_rectangle(x-3, y-3, x+CARD_W+3, y+CARD_H+3,
                                     outline="#ffd54f", width=3)

    def draw_card_back(self, x, y):
        self.canvas.create_rectangle(x, y, x+CARD_W, y+CARD_H,
                                     fill=BACK, outline="white", width=2)
        self.canvas.create_rectangle(x+5, y+5, x+CARD_W-5, y+CARD_H-5,
                                     outline="#dce6ff", width=2)

    def draw_card(self, card, x, y, selected=False):
        if not card["face_up"]:
            self.draw_card_back(x, y)
            return
        self.canvas.create_rectangle(x, y, x+CARD_W, y+CARD_H,
                                     fill=CARD_BG, outline="#333333", width=1)
        color = self.color(card["suit"])
        self.canvas.create_text(x+7, y+5, anchor="nw",
                                text=self.rank_text(card["rank"]),
                                fill=color, font=("Arial", 13, "bold"))
        self.canvas.create_text(x+7, y+22, anchor="nw", text=card["suit"],
                                fill=color, font=("Arial", 12, "bold"))
        self.canvas.create_text(x+CARD_W/2, y+CARD_H/2,
                                text=card["suit"], fill=color,
                                font=("Arial", 30, "bold"))
        if selected:
            self.outline(x, y)

    def hit_test(self, x, y):
        # Stock / waste
        if TOP_Y <= y <= TOP_Y + CARD_H:
            if 22 <= x <= 22 + CARD_W:
                return ("stock",)
            if 120 <= x <= 120 + CARD_W:
                return ("waste",)
            for i in range(4):
                fx = 414 + i * 98
                if fx <= x <= fx + CARD_W:
                    return ("foundation", i)

        # Tableau: identify the visible card under the pointer.
        if y >= TABLEAU_Y:
            col = int((x - 22) // 108)
            if 0 <= col < 7 and x >= 22 + col * 108:
                pile = self.tableau[col]
                if not pile:
                    return ("tableau", col, 0)
                cy = TABLEAU_Y
                for idx, card in enumerate(pile):
                    height = GAP_Y if card["face_up"] else 17
                    next_y = cy + height
                    if idx == len(pile) - 1 or y < next_y:
                        return ("tableau", col, idx)
                    cy = next_y
                return ("tableau", col, len(pile)-1)
        return None

    def on_click(self, event):
        target = self.hit_test(event.x, event.y)
        if not target:
            self.selected = None
            self.render()
            return

        if target[0] == "stock":
            self.draw_from_stock()
            return

        if self.selected is None:
            self.select(target)
            return

        if self.selected == target:
            self.selected = None
            self.render()
            return

        if self.try_move(self.selected, target):
            self.moves += 1
            self.selected = None
            self.check_win()
            self.render()
        else:
            # Clicking another movable card changes the selection.
            self.select(target)

    def on_double_click(self, event):
        target = self.hit_test(event.x, event.y)
        if target and target[0] in ("waste", "tableau"):
            self.select(target)
            if self.selected:
                for i in range(4):
                    if self.try_move(self.selected, ("foundation", i)):
                        self.moves += 1
                        self.selected = None
                        self.check_win()
                        self.render()
                        return
            self.render()

    def select(self, target):
        source = self.get_source_cards(target)
        if source and source[-1]["face_up"]:
            self.selected = target
        else:
            self.selected = None
        self.render()

    def get_source_cards(self, source):
        kind = source[0]
        if kind == "waste":
            return [self.waste[-1]] if self.waste else []
        if kind == "tableau":
            col, idx = source[1], source[2]
            if 0 <= col < 7 and 0 <= idx < len(self.tableau[col]):
                return self.tableau[col][idx:]
        if kind == "foundation":
            pile = self.foundations[source[1]]
            return [pile[-1]] if pile else []
        return []

    def remove_source(self, source):
        kind = source[0]
        if kind == "waste":
            return [self.waste.pop()]
        if kind == "tableau":
            col, idx = source[1], source[2]
            cards = self.tableau[col][idx:]
            del self.tableau[col][idx:]
            if self.tableau[col] and not self.tableau[col][-1]["face_up"]:
                self.tableau[col][-1]["face_up"] = True
            return cards
        if kind == "foundation":
            return [self.foundations[source[1]].pop()]
        return []

    def try_move(self, source, target):
        if not source or source[0] not in ("waste", "tableau", "foundation"):
            return False
        cards = self.get_source_cards(source)
        if not cards:
            return False
        card = cards[0]
        dest_kind = target[0]

        if dest_kind == "tableau":
            col = target[1]
            if source[0] == "tableau" and source[1] == col:
                return False
            pile = self.tableau[col]
            if not pile:
                valid = card["rank"] == 13
            else:
                top = pile[-1]
                valid = (top["face_up"] and
                         self.color(top["suit"]) != self.color(card["suit"]) and
                         top["rank"] == card["rank"] + 1)
            if not valid:
                return False
            moved = self.remove_source(source)
            self.tableau[col].extend(moved)
            return True

        if dest_kind == "foundation":
            if len(cards) != 1:
                return False
            idx = target[1]
            pile = self.foundations[idx]
            if not pile:
                valid = card["rank"] == 1 and SUITS[idx] == card["suit"]
            else:
                valid = (pile[-1]["suit"] == card["suit"] and
                         card["rank"] == pile[-1]["rank"] + 1)
            if not valid:
                return False
            self.foundations[idx].append(self.remove_source(source)[0])
            return True
        return False

    def draw_from_stock(self):
        self.selected = None
        if self.stock:
            card = self.stock.pop()
            card = {"suit": card[0], "rank": card[1], "face_up": True}
            self.waste.append(card)
        elif self.waste:
            # Recycle waste back to stock, face down.
            self.stock = [(c["suit"], c["rank"]) for c in reversed(self.waste)]
            self.waste.clear()
        self.render()

    def check_win(self):
        if sum(len(p) for p in self.foundations) == 52:
            messagebox.showinfo("Solitaire", "축하합니다! 게임에서 승리했습니다.")


if __name__ == "__main__":
    root = tk.Tk()
    game = Solitaire(root)
    game.canvas.bind("<Button-1>", game.on_click)
    game.canvas.bind("<Double-Button-1>", game.on_double_click)
    root.mainloop()

