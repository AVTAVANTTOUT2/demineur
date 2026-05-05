# Démineur (terminal, Python)

Jeu du démineur en ligne de commande, sans dépendance externe (Python 3.9+ recommandé).

## Lancer le jeu

```bash
python3 demineur.py
```

### Options

| Option | Description |
|--------|-------------|
| `--preset debutant` | 9×9, 10 mines |
| `--preset intermediaire` | 16×16, 40 mines |
| `--preset expert` | 30×16, 99 mines |
| `-H` / `--hauteur` | Hauteur du plateau |
| `-W` / `--largeur` | Largeur du plateau |
| `-m` / `--mines` | Nombre de mines |
| `--seed N` | Graine pour rejouer la même partie (débogage) |

Exemples :

```bash
python3 demineur.py --preset expert
python3 demineur.py -H 12 -W 12 -m 20
```

## Commandes en jeu

- `r L C` — révéler la case à la ligne **L** et colonne **C** (indices **à partir de 0**)
- `f L C` — poser ou retirer un drapeau
- `h` — aide
- `q` — quitter

Les numéros de ligne et de colonne sont affichés sur les bords du plateau.

## Règles implémentées

- Premier clic : les mines ne sont pas placées sur la case cliquée ni sur ses 8 voisines (coup d’ouverture toujours sûr).
- Révéler une case sans mine affiche le nombre de mines adjacentes ; les zones vides se découvrent en cascade.
- Victoire : toutes les cases sans mine sont révélées.

## Fichiers

- `demineur.py` — script principal

---

## Journal des modifications

- **2026-05-05** : Dépot public GitHub — [github.com/AVTAVANTTOUT2/demineur](https://github.com/AVTAVANTTOUT2/demineur), branche `main`, ajout d’un `.gitignore` Python.
- **2026-05-05** : Création du projet — jeu jouable dans le terminal avec préréglages débutant / intermédiaire / expert, couleurs ANSI si sortie interactive, aide intégrée.
