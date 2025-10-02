# Python Chess Game

A chess game written in Python with Pygame. It uses standard chess rules and includes sound effects.

## Features

- Standard chess rules:
  - Pawn movement and promotion
  - Castling (kingside and queenside)
  - En passant
  - Check and checkmate detection
  - Stalemate detection
  
- Sound effects for:
  - Moves
  - Captures
  - Check
  - Castling
  - Promotion
  - Game over

- Interface:
  - Move hints
  - Selected piece highlight
  - Check highlight
  - Turn indicator
  - Game status display

- Controls:
  - Reset button
  - Undo button
  - Click to select and move pieces

## Installation

1. Install Python 3.7+.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run

```bash
python chess_game.py
```

## How to Play

1. Select a piece: Click a piece of your color (White moves first).
2. Move a piece: Click a valid destination square (highlighted in yellow).
3. Reset: Click the "Reset" button.
4. Undo: Click the "Undo" button.

## Game Rules

- Pawns: Move forward one (or two from starting position); capture diagonally.
- Rooks: Move horizontally or vertically any number of squares.
- Knights: Move in an L-shape (2 in one direction, then 1 perpendicular).
- Bishops: Move diagonally any number of squares.
- Queens: Move in any direction any number of squares.
- Kings: Move one square in any direction.
- Castling: King moves two squares toward the rook; rook moves to the other side of the king.
- En Passant: Capture a pawn that just moved two squares by moving diagonally behind it.
- Check: The king is under attack.
- Checkmate: The king is in check with no legal moves.
- Stalemate: No legal moves and the king is not in check.

## File Structure

- chess_game.py — Main game file
- requirements.txt — Dependencies
- images/ — Piece images (128px and 80px)
- sounds/ — Sound effects

## Controls

- Mouse: Click to select pieces and make moves
- Reset Button: Start a new game
- Undo Button: Reverse the last move