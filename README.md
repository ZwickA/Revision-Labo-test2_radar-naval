# Labo d'entraînement — **NAVAL RADAR (1h30)**

| | |
|---|---|
| **Durée cible** | 2 × 45 min (1h30) |
| **Conditions** | Individuel, sans aide extérieure ni IA |
| **Fourni** | Squelette `naval_radar.c` (constantes, `print_menu`, `read_int` déjà écrits) |
| **Matière** | `argc`/`argv`, `srand`/`rand` sans doublon, grille 2D d'état (`const`), voisinage 3 × 3 sans débordement, passage par adresse (`NULL`), `sqrt` (`math.h`), tableau 1D à taille effective `n` |

---

## Sujet — Radar de Bataille Navale (`NAVAL RADAR`)

Vous programmez un poste radar sur une mer de **5 × 5** cases (`GRID_SIZE = 5`) où **4 navires** (`NB_SHIPS = 4`) d'une case chacun sont cachés.

Chaque case de la grille `int grid[GRID_SIZE][GRID_SIZE]` contient un état :
- `CELL_WATER` (`0`) : eau (affiché `.`) ;
- `CELL_SHIP` (`1`) : navire intact caché (affiché `.` sur le radar !) ;
- `CELL_MISS` (`2`) : tir dans l'eau (affiché `O`) ;
- `CELL_HIT` (`3`) : navire touché (affiché `X`).

Le seul fichier à modifier est `naval_radar.c`.

> Rappel : **le code est en anglais** (identificateurs, commentaires et messages affichés).

---

## Cahier des charges

### CDC-1 — Graine, boucle du menu et réinitialisation (8 points : 3 tests + 5 lecture)

- `main(int argc, char *argv[])` initialise `srand` **une seule fois** au démarrage avec `atoi(argv[1])` si un argument est passé, sinon `DEFAULT_SEED` (`42`).
- La grille `grid`, le tableau 1D `double miss_distances[MAX_SHOTS]` et tous les compteurs (`deployed`, `hits`, `misses`, `miss_count`) sont déclarés dans `main`, **avant** la boucle `while`.
- `print_menu()` et `read_int()` sont fournis :
  - `read_int` retourne `READ_OK` (`1`) en cas de succès et `READ_EOF` (`0`) en fin d'entrée ;
  - sur `READ_EOF`, `main` affiche `Unexpected end of input.` sur `stderr` et quitte avec le code **`1`**.
- Choix `0` : affiche `Leaving radar station. Goodbye.` et quitte avec le code **`0`**.
- Tant qu'aucune flotte n'est déployée (options 1 ou 2), les options `3` à `6` affichent `No fleet deployed.` et rien d'autre.
- **Réinitialisation :** chaque nouvel appel à l'option 1 ou 2 remet à zéro `hits`, `misses` et `miss_count`.

### CDC-2 — Déploiement et affichage du radar (10 points : 5 tests + 5 lecture)

- **Option 1 (`place_ships_random`)** : vide la grille (`clear_grid`), puis place exactement **4 navires distincts** à des coordonnées aléatoires `(r, c)` dans `[0..4]` (si la case contient déjà un navire, on retire au sort — **aucun doublon**). Affiche `Random fleet deployed (4 ships).`.
- **Option 2 (`place_ships_demo`)** : vide la grille (`clear_grid`), puis place les 4 navires de démonstration aux cases **`(0, 1)`**, **`(1, 3)`**, **`(3, 0)`** et **`(4, 4)`**. Affiche `Demonstration fleet loaded (4 ships).`.
- **Option 3 (`print_radar`)** : affiche la grille `5 × 5` en masquant les navires intacts (`.` pour `CELL_WATER` et `CELL_SHIP`, `O` pour `CELL_MISS`, `X` pour `CELL_HIT`) :

```
   | C0 C1 C2 C3 C4
---+---------------
R0 |  .  .  .  .  .
R1 |  .  .  .  .  .
R2 |  .  .  .  .  .
R3 |  .  .  .  .  .
R4 |  .  .  .  .  .
```

Gabarits : en-tête `"   |"` puis `" C%d"`, filet `"---+"` puis `"---"` par colonne, chaque ligne `"R%d |"` puis `"  %c"` par colonne.

### CDC-3 — Sonar 3 × 3 sans débordement (8 points : 4 tests + 4 lecture)

- **Option 4 (`sonar_scan`)** : demande `Row [0..4] : ` puis `Col [0..4] : ` via `read_int`.
- `sonar_scan(const int grid[][GRID_SIZE], int row, int col)` compte le nombre de **navires intacts** (`CELL_SHIP`) dans la zone **3 × 3** centrée en `(row, col)` (lignes `row - 1` à `row + 1`, colonnes `col - 1` à `col + 1`), en ignorant tout indice hors de `[0..GRID_SIZE - 1]` (aucun accès hors bornes sur les bords ou les coins).
- Sortie pour `(0, 0)` et `(1, 2)` sur la flotte de démonstration :

```
Sonar at (R0, C0) : 1 ship(s) detected in 3x3 area.
Sonar at (R1, C2) : 2 ship(s) detected in 3x3 area.
```

### CDC-4 — Tir, passage par adresse (`NULL`) et distance `math.h` (8 points : 4 tests + 4 lecture)

- **Option 5** : demande `Row [0..4] : ` puis `Col [0..4] : ` via `read_int`, puis appelle `fire_shot(grid, row, col, &nearest)`.
- `nearest_ship_distance(const int grid[][GRID_SIZE], int row, int col)` retourne la distance euclidienne (`sqrt`) entre `(row, col)` et le navire intact (`CELL_SHIP`) le plus proche, ou **`-1.0`** s'il ne reste aucun navire intact.
- `fire_shot(int grid[][GRID_SIZE], int row, int col, double *nearest_dist)` :
  - vérifie **`nearest_dist != NULL`** en début de fonction (retourne `SHOT_INVALID` si nul) ;
  - si la case a déjà été ciblée (`CELL_HIT` ou `CELL_MISS`), ne modifie ni la grille ni `*nearest_dist` et retourne `SHOT_ALREADY` ;
  - si c'est un `CELL_SHIP`, passe la case à `CELL_HIT`, écrit `*nearest_dist = nearest_ship_distance(grid, row, col)` et retourne `SHOT_HIT` ;
  - si c'est `CELL_WATER`, passe la case à `CELL_MISS`, écrit `*nearest_dist = nearest_ship_distance(grid, row, col)` et retourne `SHOT_MISS`.
- Affichages dans `main` :
  - `SHOT_ALREADY` : `Already targeted (R%d, C%d).\n` (ne compte pas dans les stats).
  - `SHOT_HIT` : si `count_ships_remaining(grid) > 0`, `HIT at (R%d, C%d)! Ships remaining : %d\n`, sinon `HIT at (R%d, C%d)! All ships sunk!\n`.
  - `SHOT_MISS` : si `nearest >= 0.0`, `MISS at (R%d, C%d)! Nearest ship : %.2f\n` (et enregistre `nearest` dans `miss_distances[]` si `miss_count < MAX_SHOTS`), sinon `MISS at (R%d, C%d)! No ships remaining.\n`.

### CDC-5 — Historique 1D et rapport de mission (6 points : 2 tests + 4 lecture)

- **Option 6** : affiche le bilan de la mission à l'aide de `count_ships_remaining` et `min_distance(const double distances[], int n)` (retourne `-1.0` si `n <= 0`) :

```
--- MISSION REPORT ---
Shots fired   : 3
Hits          : 1
Misses        : 2
Accuracy      : 33.3 %
Ships left    : 3
Closest miss  : 1.00
Miss history  : 1.00 1.41
```

- La précision vaut `0.0 %` si aucun tir n'a été effectué (pas de division par zéro), sinon `100.0 * hits / total_shots`.
- Si `miss_count == 0`, afficher `Closest miss  : n/a` et ne pas afficher la ligne `Miss history`.

---

## Contraintes techniques

- Un seul fichier `naval_radar.c`, aucune variable globale.
- Tout tableau passé en lecture seule est déclaré `const`.
- Tout pointeur reçu en paramètre est testé `!= NULL`.
- Aucune fonction de calcul n'appelle `printf`.
- Au plus **3 niveaux d'imbrication** par fonction (hors boucle du menu et `switch`).
- Compilation `-std=c2x -Wall -Wextra` sans avertissement.

## Compilation et tests

```bash
make                    # compile naval_radar.c -> ./app
make warnings           # vérifie 0 avertissement
make check              # lance tous les tests Baygon (niveaux 1 à 4)
make check LEVEL=1      # uniquement les cas de l'énoncé
make check GROUP=CDC-3  # uniquement un exercice
```

## Stratégie 1h30

| Temps | Étape |
|---|---|
| 0–10 min | `srand` (`argc`/`argv`), variables avant le `while`, squelette du `switch` + garde |
| 10–30 min | CDC-2 : `clear_grid`, `place_ships_demo`, `place_ships_random`, `print_radar` |
| 30–45 min | CDC-3 : `sonar_scan` (attention aux bornes sur les coins !) |
| 45–65 min | CDC-4 : `count_ships_remaining`, `nearest_ship_distance`, `fire_shot` (`NULL`) |
| 65–75 min | CDC-5 : `min_distance` et rapport de mission (cas 0 tir / 0 raté) |
| 75–90 min | `make warnings` + `make check`, relecture qualité (`const`, commentaires) |

## Barème (50 points)

| Partie | Tests | Lecture | Total |
|---|---:|---:|---:|
| CDC-1 Graine, menu, garde, reset, `EOF` | 3 | 5 | 8 |
| CDC-2 Déploiement sans doublon et radar | 5 | 5 | 10 |
| CDC-3 Sonar 3 × 3 sans débordement | 4 | 4 | 8 |
| CDC-4 Tir, `NULL`, `sqrt` par adresse | 4 | 4 | 8 |
| CDC-5 Historique 1D et rapport de mission | 2 | 4 | 6 |
| QUAL Qualité (compilation, `const`, style, commentaires) | 2 | 8 | 10 |
| **Total** | **20** | **30** | **50** |
