import tkinter as tk
import random
import requests

# ============================================================
#                   MOCK API LAYER (REPLACEABLE)
# ============================================================
class CasinoAPI:
    """
    Replace these methods with real API calls.
    For example:
       requests.post("https://casino.com/blackjack/hit", json=data)
    """

    def get_initial_chips(self):
        return 500  # Mock

    def blackjack_draw_card(self):
        ranks = list(range(1, 14))
        return random.choice(ranks)

    def roulette_spin(self):
        return random.randint(0, 36), random.choice(["red", "black", "green"])

    def slot_spin(self):
        symbols = ["🍒", "🔔", "💎", "7️⃣", "⭐"]
        return [random.choice(symbols) for _ in range(3)]


api = CasinoAPI()


# ============================================================
#                       MAIN APP
# ============================================================
class CasinoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Casino")
        self.balance = api.get_initial_chips()

        self.main_menu()

    # ------------------------------------------------------------
    def main_menu(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text="🎰 Python Casino", font=("Arial", 24)).pack(pady=20)

        tk.Label(self.root, text=f"Chip Balance: {self.balance}", font=("Arial", 16)).pack(pady=10)

        tk.Button(self.root, text="Blackjack", width=20, command=self.blackjack).pack(pady=5)
        tk.Button(self.root, text="Roulette", width=20, command=self.roulette).pack(pady=5)
        tk.Button(self.root, text="Slot Machine", width=20, command=self.slots).pack(pady=5)

        tk.Button(self.root, text="Exit", width=20, command=self.root.quit).pack(pady=20)

    # ============================================================
    #                         BLACKJACK
    # ============================================================
    def blackjack(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.bj_player = []
        self.bj_dealer = []

        tk.Label(self.root, text="🂡 Blackjack", font=("Arial", 24)).pack(pady=10)

        self.bj_status = tk.Label(self.root, text="", font=("Arial", 16))
        self.bj_status.pack()

        self.bj_player_label = tk.Label(self.root, text="", font=("Arial", 16))
        self.bj_player_label.pack()

        self.bj_dealer_label = tk.Label(self.root, text="", font=("Arial", 16))
        self.bj_dealer_label.pack()

        bottom = tk.Frame(self.root)
        bottom.pack(pady=20)

        tk.Button(bottom, text="Hit", width=10, command=self.bj_hit).grid(row=0, column=0, padx=5)
        tk.Button(bottom, text="Stand", width=10, command=self.bj_stand).grid(row=0, column=1, padx=5)
        tk.Button(bottom, text="Back", width=10, command=self.main_menu).grid(row=0, column=2, padx=5)

        self.bj_start()

    def bj_value(self, hand):
        value = 0
        aces = 0
        for card in hand:
            if card > 10:
                value += 10
            elif card == 1:
                aces += 1
                value += 11
            else:
                value += card

        while value > 21 and aces:
            value -= 10
            aces -= 1

        return value

    def bj_start(self):
        self.bj_player = [api.blackjack_draw_card(), api.blackjack_draw_card()]
        self.bj_dealer = [api.blackjack_draw_card(), api.blackjack_draw_card()]
        self.bj_update_labels()

    def bj_update_labels(self):
        self.bj_player_label.config(
            text=f"Player Hand: {self.bj_player}  (Value: {self.bj_value(self.bj_player)})"
        )
        self.bj_dealer_label.config(
            text=f"Dealer Hand: [{self.bj_dealer[0]}, ?]"
        )

    def bj_hit(self):
        self.bj_player.append(api.blackjack_draw_card())
        self.bj_update_labels()
        if self.bj_value(self.bj_player) > 21:
            self.bj_status.config(text="BUST! You lose 50 chips.")
            self.balance -= 50

    def bj_stand(self):
        player_total = self.bj_value(self.bj_player)

        # Dealer hits
        while self.bj_value(self.bj_dealer) < 17:
            self.bj_dealer.append(api.blackjack_draw_card())

        dealer_total = self.bj_value(self.bj_dealer)

        self.bj_dealer_label.config(
            text=f"Dealer Hand: {self.bj_dealer} (Value: {dealer_total})"
        )

        if dealer_total > 21 or player_total > dealer_total:
            self.bj_status.config(text="You WIN! +50 chips")
            self.balance += 50
        elif dealer_total == player_total:
            self.bj_status.config(text="Push. No chips won.")
        else:
            self.bj_status.config(text="Dealer wins. -50 chips")
            self.balance -= 50


    # ============================================================
    #                         ROULETTE
    # ============================================================
    def roulette(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text="🎡 Roulette", font=("Arial", 24)).pack(pady=10)
        self.roulette_status = tk.Label(self.root, text="", font=("Arial", 16))
        self.roulette_status.pack()

        tk.Button(self.root, text="Bet on Red (50)", width=20,
                  command=lambda: self.roulette_spin("red")).pack(pady=5)
        tk.Button(self.root, text="Bet on Black (50)", width=20,
                  command=lambda: self.roulette_spin("black")).pack(pady=5)
        tk.Button(self.root, text="Bet on Green (50)", width=20,
                  command=lambda: self.roulette_spin("green")).pack(pady=5)

        tk.Button(self.root, text="Back", width=20, command=self.main_menu).pack(pady=20)

    def roulette_spin(self, bet):
        number, color = api.roulette_spin()

        if color == bet:
            self.balance += 50
            self.roulette_status.config(text=f"Result: {number} {color} — You WIN +50!")
        else:
            self.balance -= 50
            self.roulette_status.config(text=f"Result: {number} {color} — You lose -50.")


    # ============================================================
    #                         SLOT MACHINE
    # ============================================================
    def slots(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text="🎰 Slot Machine", font=("Arial", 24)).pack(pady=10)

        self.slot_label = tk.Label(self.root, text="---", font=("Arial", 30))
        self.slot_label.pack(pady=30)

        self.slot_status = tk.Label(self.root, text="", font=("Arial", 16))
        self.slot_status.pack()

        tk.Button(self.root, text="Spin (Cost 25)", width=20, command=self.slot_spin).pack(pady=10)
        tk.Button(self.root, text="Back", width=20, command=self.main_menu).pack(pady=20)

    def slot_spin(self):
        self.balance -= 25
        result = api.slot_spin()
        self.slot_label.config(text=" ".join(result))

        if len(set(result)) == 1:
            self.balance += 200
            self.slot_status.config(text="JACKPOT! +200 chips!")
        elif len(set(result)) == 2:
            self.balance += 50
            self.slot_status.config(text="Nice! Two match +50 chips")
        else:
            self.slot_status.config(text="No match. Try again.")


# ============================================================
#                 RUN THE APP
# ============================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = CasinoApp(root)
    root.mainloop()