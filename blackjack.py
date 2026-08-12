#!/usr/bin/env python3
"""
=====================================================
   T W E N T Y - O N E   -   C A S I N O   E D.
   (c) 199X  -  a little DOS-style blackjack table
=====================================================

Classic terminal blackjack in the spirit of those old
DOS card games: boxy ASCII cards, a green felt border,
and a dealer that plays by house rules (stands on 17).

Run it with:   python3 blackjack.py
"""

import random
import time
import sys
import os

# ---------------------------------------------------------------
#  Retro terminal color codes (ANSI) — works in most terminals.
#  If your terminal doesn't support color, it still runs fine,
#  just without the green-felt tint.
# ---------------------------------------------------------------
class C:
    RESET   = "\033[0m"
    GREEN   = "\033[32m"
    BGREEN  = "\033[1;32m"
    RED     = "\033[31m"
    BRED    = "\033[1;31m"
    YELLOW  = "\033[33m"
    BYELLOW = "\033[1;33m"
    WHITE   = "\033[37m"
    BWHITE  = "\033[1;37m"
    CYAN    = "\033[36m"
    DIM     = "\033[2m"


SUITS = ["\u2660", "\u2663", "\u2665", "\u2666"]   # spades, clubs, hearts, diamonds
RED_SUITS = {"\u2665", "\u2666"}
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]

CARD_W = 9   # interior width of an ascii card


# ---------------------------------------------------------------
#  Card / deck helpers
# ---------------------------------------------------------------
def new_shoe(n_decks=1):
    shoe = [(r, s) for _ in range(n_decks) for s in SUITS for r in RANKS]
    random.shuffle(shoe)
    return shoe


def card_value(card):
    rank, _ = card
    if rank == "A":
        return 11
    if rank in ("J", "Q", "K"):
        return 10
    return int(rank)


def hand_value(hand):
    total = sum(card_value(c) for c in hand)
    aces = sum(1 for c in hand if c[0] == "A")
    while total > 21 and aces:
        total -= 10
        aces -= 1
    return total


def is_blackjack(hand):
    return len(hand) == 2 and hand_value(hand) == 21


# ---------------------------------------------------------------
#  ASCII card rendering — tall boxy underscore/pipe frame:
#
#    _________
#   |         |
#   |A        |
#   |         |
#   |    ♠    |
#   |         |
#   |        A|
#   |_________|
#
# ---------------------------------------------------------------
def _center_plain(text, width):
    """Center `text` (no ANSI codes) in `width` columns, return (left_pad, right_pad)."""
    pad = width - len(text)
    left = pad // 2
    right = pad - left
    return " " * left, " " * right


def _face_down_card():
    top = " " + "_" * CARD_W
    marks = "?" * (CARD_W - 2)
    l, r = _center_plain(marks, CARD_W)
    lines = [
        top,
        "|" + " " * CARD_W + "|",
        "|" + l + f"{C.DIM}{marks}{C.RESET}" + r + "|",
        "|" + " " * CARD_W + "|",
        "|" + " " * CARD_W + "|",
        "|" + " " * CARD_W + "|",
        "|" + "_" * CARD_W + "|",
    ]
    return lines


def _face_up_card(card):
    rank, suit = card
    color = C.BRED if suit in RED_SUITS else C.BWHITE
    rank_l = rank.ljust(2)
    rank_r = rank.rjust(2)
    sl, sr = _center_plain(suit, CARD_W)

    top = " " + "_" * CARD_W
    row1 = "|" + " " * CARD_W + "|"
    row2 = "|" + f"{color}{rank_l}{C.RESET}" + " " * (CARD_W - 2) + "|"
    row3 = "|" + " " * CARD_W + "|"
    row4 = "|" + sl + f"{color}{suit}{C.RESET}" + sr + "|"
    row5 = "|" + " " * (CARD_W - 2) + f"{color}{rank_r}{C.RESET}" + "|"
    bot = "|" + "_" * CARD_W + "|"
    return [top, row1, row2, row3, row4, row5, bot]


def render_cards(hand, hide_first=False):
    """Return a list of strings (rows) for a hand of cards, side by side."""
    all_cards = []
    for i, card in enumerate(hand):
        if hide_first and i == 0:
            all_cards.append(_face_down_card())
        else:
            all_cards.append(_face_up_card(card))

    rows = []
    for row_i in range(7):
        rows.append("  ".join(card_lines[row_i] for card_lines in all_cards))
    return rows


def print_hand(label, hand, score_label, hide_first=False):
    print(f"{C.BYELLOW}{label}{C.RESET}  {C.DIM}{score_label}{C.RESET}")
    for line in render_cards(hand, hide_first=hide_first):
        print("  " + line)
    print()


# ---------------------------------------------------------------
#  Table dressing
# ---------------------------------------------------------------
def clear():
    os.system("cls" if os.name == "nt" else "clear")


def banner():
    print(f"{C.BGREEN}")
    print("=" * 58)
    print("        T W E N T Y - O N E   *   C A S I N O ED.")
    print("        dealer stands on 17  -  blackjack pays 3:2")
    print("=" * 58)
    print(f"{C.RESET}")


def divider():
    print(f"{C.GREEN}{'-' * 58}{C.RESET}")


def type_out(msg, delay=0.012, color=C.BWHITE):
    for ch in msg:
        sys.stdout.write(color + ch + C.RESET)
        sys.stdout.flush()
        time.sleep(delay)
    print()


def press_enter():
    try:
        input(f"{C.DIM}            [ press ENTER to continue ]{C.RESET}")
    except EOFError:
        pass


# ---------------------------------------------------------------
#  Betting
# ---------------------------------------------------------------
def ask_bet(bankroll):
    while True:
        raw = input(f"{C.BYELLOW}Bankroll: ${bankroll}   Place your bet: ${C.RESET}").strip()
        if not raw.isdigit():
            print(f"{C.RED}  Enter a whole number, friend.{C.RESET}")
            continue
        bet = int(raw)
        if bet <= 0:
            print(f"{C.RED}  Bet has to be more than nothing.{C.RESET}")
            continue
        if bet > bankroll:
            print(f"{C.RED}  You don't have that much on the table.{C.RESET}")
            continue
        return bet


def ask_action(can_double):
    opts = "[H]it  [S]tand" + ("  [D]ouble Down" if can_double else "")
    while True:
        choice = input(f"{C.CYAN}{opts} > {C.RESET}").strip().lower()
        if choice in ("h", "hit"):
            return "hit"
        if choice in ("s", "stand"):
            return "stand"
        if can_double and choice in ("d", "double"):
            return "double"
        print(f"{C.RED}  Didn't catch that — try again.{C.RESET}")


# ---------------------------------------------------------------
#  One round of play
# ---------------------------------------------------------------
def play_round(bankroll):
    shoe = new_shoe(n_decks=1)
    if len(shoe) < 15:
        shoe = new_shoe(n_decks=1)

    bet = ask_bet(bankroll)

    player = [shoe.pop(), shoe.pop()]
    dealer = [shoe.pop(), shoe.pop()]

    clear()
    banner()
    print_hand("DEALER", dealer, "? + " + str(card_value(dealer[1])), hide_first=True)
    divider()
    print_hand("YOU", player, f"score: {hand_value(player)}")

    # Natural blackjack check
    if is_blackjack(player) or is_blackjack(dealer):
        divider()
        print_hand("DEALER", dealer, f"score: {hand_value(dealer)}")
        print_hand("YOU", player, f"score: {hand_value(player)}")
        return settle(bankroll, bet, player, dealer)

    # Player's turn
    while True:
        can_double = (len(player) == 2 and bet * 2 <= bankroll)
        action = ask_action(can_double)

        if action == "hit":
            player.append(shoe.pop())
        elif action == "double":
            bet *= 2
            player.append(shoe.pop())
        # stand or double both fall through appropriately below

        clear()
        banner()
        print_hand("DEALER", dealer, "? + " + str(card_value(dealer[1])), hide_first=True)
        divider()
        print_hand("YOU", player, f"score: {hand_value(player)}")

        if hand_value(player) > 21:
            type_out("BUST! The house takes this one.", color=C.BRED)
            break
        if action == "double":
            break
        if action == "stand":
            break
        if hand_value(player) == 21:
            break

    # Dealer's turn
    if hand_value(player) <= 21:
        divider()
        type_out("Dealer reveals...", color=C.YELLOW)
        time.sleep(0.4)
        while hand_value(dealer) < 17:
            dealer.append(shoe.pop())
            clear()
            banner()
            print_hand("DEALER", dealer, f"score: {hand_value(dealer)}")
            divider()
            print_hand("YOU", player, f"score: {hand_value(player)}")
            time.sleep(0.6)

    clear()
    banner()
    print_hand("DEALER", dealer, f"score: {hand_value(dealer)}")
    divider()
    print_hand("YOU", player, f"score: {hand_value(player)}")

    return settle(bankroll, bet, player, dealer)


def settle(bankroll, bet, player, dealer):
    p = hand_value(player)
    d = hand_value(dealer)
    p_bj = is_blackjack(player)
    d_bj = is_blackjack(dealer)

    divider()
    if p_bj and d_bj:
        type_out("Push — you both hold blackjack.", color=C.YELLOW)
        delta = 0
    elif p_bj:
        delta = (bet * 3) // 2
        type_out(f"BLACKJACK! You win ${delta}.", color=C.BGREEN)
    elif d_bj:
        delta = -bet
        type_out(f"Dealer has blackjack. You lose ${bet}.", color=C.BRED)
    elif p > 21:
        delta = -bet
        type_out(f"You busted. You lose ${bet}.", color=C.BRED)
    elif d > 21:
        delta = bet
        type_out(f"Dealer busts! You win ${bet}.", color=C.BGREEN)
    elif p > d:
        delta = bet
        type_out(f"You win ${bet}! ({p} beats {d})", color=C.BGREEN)
    elif p < d:
        delta = -bet
        type_out(f"Dealer wins. ({d} beats {p}) You lose ${bet}.", color=C.BRED)
    else:
        delta = 0
        type_out(f"Push — both show {p}.", color=C.YELLOW)

    bankroll += delta
    print()
    print(f"{C.BYELLOW}Bankroll now: ${bankroll}{C.RESET}")
    divider()
    return bankroll


# ---------------------------------------------------------------
#  Main loop
# ---------------------------------------------------------------
def main():
    clear()
    banner()
    type_out("Welcome to the table. House chips only — nothing real at stake.", color=C.WHITE)
    print()
    bankroll = 500

    while True:
        if bankroll <= 0:
            print(f"{C.BRED}You're out of chips. The house spots you a fresh $500.{C.RESET}")
            bankroll = 500
            press_enter()

        bankroll = play_round(bankroll)
        press_enter()

        again = input(f"{C.CYAN}Play another hand? [Y/n] {C.RESET}").strip().lower()
        if again == "n" or again == "no":
            break
        clear()
        banner()

    clear()
    banner()
    type_out(f"Cashing out with ${bankroll}. Thanks for playing!", color=C.BGREEN)
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{C.YELLOW}Table closed. See you next time.{C.RESET}")
