# CS4701-ConnectFour

## Setup

```bash
python3 -m venv venv
source venv/bin/activate    # Mac/Linux
pip install -r requirements.txt
```

## Run

```bash
python3 app.py
```

## Project Structure

```
models/         - Data classes (Board, GameSettings)
algos/          - AI algorithms (Minimax with alpha-beta pruning)
helpers/        - GUI, setup screen, stats logging, transcript
app.py          - Entry point
```

---

## Assignment Specification

**CS470/570 — Artificial Intelligence | Project #2**

### Goal

Write a program to play Connect Four against a human opponent and against itself, and collect data on the game play.

Connect Four is played on a vertical board with 7 columns each 6 positions high. Players alternate dropping different colored pieces into one of the 7 columns. Once a column is filled (6 pieces) it is no longer a legal move. The goal is to get four pieces in a row — vertically, horizontally, or diagonally. A tie occurs if the board fills without anyone connecting four. This is a relatively easy game for computers because of the low branching factor.

---

### Requirements

- Must use a **minimax search algorithm** (may be coded as negamax) with **alpha-beta pruning**
- User must be able to choose which side goes first, or set the program to play against itself
- Board must be displayed after each move (text-based or graphical)
- Maximum search depth (look-ahead / difficulty) must be adjustable at game start

---

### Algorithms

An evaluation heuristic is required since searching the entire game tree is not feasible. A correctly implemented minimax/negamax algorithm should:

- Always **block** a potential opponent win (3 in a row → place a blocking piece)
- Always **take** a winning move when one is available

Optional additions: move reordering, selective deepening (quiescent search), depth-based tie-breaking.

---

### Analysis

Run the program against itself to measure performance across conditions. Results should be recorded in a table like the one below. If move reordering or selective deepening is included, add separate rows with those features on and off. Because minimax is deterministic, each condition only needs to be run once.

| Algorithm | Explored States | Time / Move | Outcome |
|---|---|---|---|
| Minimax depth X | | | |
| Minimax depth X+1 | | | |
| Minimax depth X+2 | | | |
| Minimax + alpha-beta depth X | | | |
| Minimax + alpha-beta depth X+1 | | | |
| Minimax + alpha-beta depth X+2 | | | |

---

### Hand-In

A typed write-up containing:

1. **Abstract** — summary of what was done and the results
2. **Algorithm section** — including:
   - A brief description of the minimax algorithm
   - A description of any additional features (alpha-beta pruning, move ordering, selective evaluation, etc.)
   - A description of the evaluation function (examples are very helpful)
3. **Results table** — matching the format above
4. **Sample gameplay** — showing the program correctly takes wins and blocks the opponent
5. **Conclusions** — including:
   - Strengths and weaknesses of the program
   - How well the program played
   - Improvements you would like to make
6. **Code** — may be a link to a repository