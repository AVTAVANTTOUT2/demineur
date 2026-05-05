#!/usr/bin/env python3
"""
Démineur jouable dans le terminal.
Entrées : r L C (révéler), f L C (drapeau), q (quitter), h (aide).
"""

from __future__ import annotations

import argparse
import random
import re
import sys
from dataclasses import dataclass
from typing import List, Optional, Set, Tuple


@dataclass
class Cell:
    mine: bool = False
    revealed: bool = False
    flagged: bool = False
    adjacent: int = 0


def voisins(r: int, c: int, h: int, w: int) -> List[Tuple[int, int]]:
    out: List[Tuple[int, int]] = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w:
                out.append((nr, nc))
    return out


def creer_plateau(hauteur: int, largeur: int) -> List[List[Cell]]:
    return [[Cell() for _ in range(largeur)] for _ in range(hauteur)]


def placer_mines(
    plateau: List[List[Cell]],
    nb_mines: int,
    exclure: Set[Tuple[int, int]],
    rng: random.Random,
) -> None:
    h, w = len(plateau), len(plateau[0])
    cases = [(r, c) for r in range(h) for c in range(w) if (r, c) not in exclure]
    n = min(nb_mines, len(cases))
    if n < 1:
        return
    choix = rng.sample(cases, n)
    for r, c in choix:
        plateau[r][c].mine = True
    for r in range(h):
        for c in range(w):
            if plateau[r][c].mine:
                continue
            plateau[r][c].adjacent = sum(
                1 for nr, nc in voisins(r, c, h, w) if plateau[nr][nc].mine
            )


def reveler(plateau: List[List[Cell]], r: int, c: int) -> bool:
    """Révèle une cellule. Retourne False si mine (défaite)."""
    cell = plateau[r][c]
    if cell.flagged or cell.revealed:
        return True
    cell.revealed = True
    if cell.mine:
        return False
    h, w = len(plateau), len(plateau[0])
    if cell.adjacent == 0:
        pile = [(r, c)]
        while pile:
            cr, cc = pile.pop()
            for nr, nc in voisins(cr, cc, h, w):
                ncell = plateau[nr][nc]
                if ncell.revealed or ncell.flagged or ncell.mine:
                    continue
                ncell.revealed = True
                if ncell.adjacent == 0:
                    pile.append((nr, nc))
    return True


def victoire(plateau: List[List[Cell]]) -> bool:
    h, w = len(plateau), len(plateau[0])
    for r in range(h):
        for c in range(w):
            cell = plateau[r][c]
            if not cell.mine and not cell.revealed:
                return False
    return True


# Couleurs ANSI (chiffres 1–8)
_COULEURS = [
    "",
    "\033[94m",  # 1 bleu
    "\033[92m",  # 2 vert
    "\033[91m",  # 3 rouge
    "\033[95m",  # 4 magenta
    "\033[33m",  # 5 jaune/orange
    "\033[96m",  # 6 cyan
    "\033[97m",  # 7 blanc
    "\033[90m",  # 8 gris
]
_RESET = "\033[0m"
_DIM = "\033[2m"


def fmt_cell(cell: Cell, use_color: bool) -> str:
    if cell.flagged and not cell.revealed:
        enc = (getattr(sys.stdout, "encoding", None) or "").upper()
        s = "⚑" if "UTF" in enc else "F"
        if use_color:
            return f"\033[93m{s}{_RESET}"
        return s
    if not cell.revealed:
        enc = (getattr(sys.stdout, "encoding", None) or "").upper()
        s = "·" if "UTF" in enc else "."
        if use_color:
            return f"{_DIM}{s}{_RESET}"
        return s
    if cell.mine:
        s = "*"
        if use_color:
            return f"\033[101m\033[97m{s}{_RESET}"
        return s
    if cell.adjacent == 0:
        return " "
    n = str(cell.adjacent)
    if use_color and 1 <= cell.adjacent <= 8:
        return f"{_COULEURS[cell.adjacent]}{n}{_RESET}"
    return n


def afficher(plateau: List[List[Cell]], use_color: bool) -> None:
    h, w = len(plateau), len(plateau[0])
    pad = max(2, len(str(h - 1))) + 1
    header = " " * pad + "".join(f"{c:>2}" for c in range(w))
    print(header)
    for r in range(h):
        row = f"{r:>{pad - 1}} " + "".join(f" {fmt_cell(plateau[r][c], use_color)}" for c in range(w))
        print(row)


def parse_cmd(line: str) -> Optional[Tuple[str, Optional[int], Optional[int]]]:
    line = line.strip().lower()
    if not line:
        return None
    if line in ("q", "quit", "quitter"):
        return ("q", None, None)
    if line in ("h", "help", "aide", "?"):
        return ("h", None, None)
    m = re.match(r"^(r|f|reveler|drapeau)\s+(\d+)\s+(\d+)\s*$", line)
    if m:
        action = m.group(1)
        r, c = int(m.group(2)), int(m.group(3))
        kind = "r" if action in ("r", "reveler") else "f"
        return (kind, r, c)
    # r3 4 ou f3 4 sans espace entre lettre et chiffre
    m2 = re.match(r"^([rf])(\d+)\s+(\d+)\s*$", line)
    if m2:
        return (m2.group(1), int(m2.group(2)), int(m2.group(3)))
    return None


def run(
    hauteur: int,
    largeur: int,
    nb_mines: int,
    seed: Optional[int] = None,
) -> None:
    rng = random.Random(seed)
    plateau = creer_plateau(hauteur, largeur)
    mines_placees = False
    use_color = sys.stdout.isatty()

    print("=== Démineur ===")
    print("Commandes : r L C  (révéler),  f L C  (drapeau),  q  (quitter),  h  (aide)")
    print(f"Plateau {largeur}×{hauteur}, {nb_mines} mines.\n")

    while True:
        afficher(plateau, use_color)
        mines_rest = nb_mines - sum(
            1 for r in range(hauteur) for c in range(largeur) if plateau[r][c].flagged
        )
        print(f"Mines restantes (estimé) : {mines_rest}")

        try:
            line = input("> ")
        except EOFError:
            print("\nAu revoir.")
            return

        parsed = parse_cmd(line)
        if parsed is None:
            print("Entrée non reconnue. Tapez h pour l'aide.")
            continue
        kind, r, c = parsed
        if kind == "q":
            print("Au revoir.")
            return
        if kind == "h":
            print("""
  r L C     Révéler la case ligne L, colonne C (indices à partir de 0)
  f L C     Poser / retirer un drapeau sur la case
  q         Quitter
  Exemple : r 0 0   ou   f 3 7
            """.strip())
            continue

        assert r is not None and c is not None
        if not (0 <= r < hauteur and 0 <= c < largeur):
            print(f"Coordonnées hors plateau (0≤L<{hauteur}, 0≤C<{largeur}).")
            continue

        if kind == "f":
            cell = plateau[r][c]
            if cell.revealed:
                print("Case déjà révélée.")
            else:
                cell.flagged = not cell.flagged
            continue

        # révéler
        cell = plateau[r][c]
        if cell.flagged:
            print("Retirez le drapeau avant de révéler.")
            continue
        if cell.revealed:
            continue

        if not mines_placees:
            excl = set(voisins(r, c, hauteur, largeur))
            excl.add((r, c))
            placer_mines(plateau, nb_mines, excl, rng)
            mines_placees = True

        if not reveler(plateau, r, c):
            afficher(plateau, use_color)
            print("Boom ! Vous avez perdu.")
            return

        if victoire(plateau):
            afficher(plateau, use_color)
            print("Bravo ! Toutes les cases sûres sont découvertes.")
            return


def main() -> None:
    p = argparse.ArgumentParser(description="Démineur en terminal")
    p.add_argument("--hauteur", "-H", type=int, default=9, help="Hauteur du plateau")
    p.add_argument("--largeur", "-W", type=int, default=9, help="Largeur du plateau")
    p.add_argument("--mines", "-m", type=int, default=10, help="Nombre de mines")
    p.add_argument("--preset", choices=("debutant", "intermediaire", "expert"), help="Préréglage")
    p.add_argument("--seed", type=int, default=None, help="Graine aléatoire (tests)")

    args = p.parse_args()
    h, w, m = args.hauteur, args.largeur, args.mines
    if args.preset == "debutant":
        h, w, m = 9, 9, 10
    elif args.preset == "intermediaire":
        h, w, m = 16, 16, 40
    elif args.preset == "expert":
        h, w, m = 16, 30, 99

    max_m = h * w - 9
    if m < 1:
        print("Il faut au moins une mine.", file=sys.stderr)
        sys.exit(1)
    if m > max_m:
        print(f"Trop de mines pour cette taille (max conseillé ~{max_m}).", file=sys.stderr)
        sys.exit(1)

    run(h, w, m, seed=args.seed)


if __name__ == "__main__":
    main()
