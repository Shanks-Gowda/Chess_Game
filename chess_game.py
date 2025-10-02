import pygame
import os
import sys
from typing import List, Tuple, Optional, Dict
from enum import Enum
import copy

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
WINDOW_SIZE = 700
BOARD_SIZE = 8
SQUARE_SIZE = WINDOW_SIZE // BOARD_SIZE
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_SQUARE = (240, 217, 181)
DARK_SQUARE = (181, 136, 99)
HIGHLIGHT = (124, 252, 0)
MOVE_HINT = (255, 255, 0)
CHECK_HIGHLIGHT = (255, 0, 0)

class PieceType(Enum):
    PAWN = "pawn"
    ROOK = "rook"
    KNIGHT = "knight"
    BISHOP = "bishop"
    QUEEN = "queen"
    KING = "king"

class Color(Enum):
    WHITE = "white"
    BLACK = "black"

class Piece:
    def __init__(self, piece_type: PieceType, color: Color, position: Tuple[int, int]):
        self.piece_type = piece_type
        self.color = color
        self.position = position
        self.has_moved = False
        self.en_passant_target = False
        
    def get_image_path(self) -> str:
        size = "128px" if SQUARE_SIZE >= 80 else "80px"
        return f"images/imgs-{size}/{self.color.value}_{self.piece_type.value}.png"
    
    def get_valid_moves(self, board: 'ChessBoard') -> List[Tuple[int, int]]:
        moves = []
        row, col = self.position
        
        if self.piece_type == PieceType.PAWN:
            moves = self._get_pawn_moves(board)
        elif self.piece_type == PieceType.ROOK:
            moves = self._get_rook_moves(board)
        elif self.piece_type == PieceType.KNIGHT:
            moves = self._get_knight_moves(board)
        elif self.piece_type == PieceType.BISHOP:
            moves = self._get_bishop_moves(board)
        elif self.piece_type == PieceType.QUEEN:
            moves = self._get_queen_moves(board)
        elif self.piece_type == PieceType.KING:
            moves = self._get_king_moves(board)
            
        return moves
    
    def can_attack_position(self, board: 'ChessBoard', target_pos: Tuple[int, int]) -> bool:
        """Check if this piece can attack a specific position without recursion"""
        row, col = self.position
        target_row, target_col = target_pos
        
        if self.piece_type == PieceType.PAWN:
            # Pawns attack diagonally
            direction = -1 if self.color == Color.WHITE else 1
            if abs(target_col - col) == 1 and target_row == row + direction:
                return True
        elif self.piece_type == PieceType.ROOK:
            # Rooks move horizontally and vertically
            if target_row == row or target_col == col:
                return self._can_move_to_position(board, target_pos, [(0, 1), (0, -1), (1, 0), (-1, 0)])
        elif self.piece_type == PieceType.KNIGHT:
            # Knights move in L-shape
            knight_moves = [
                (-2, -1), (-2, 1), (-1, -2), (-1, 2),
                (1, -2), (1, 2), (2, -1), (2, 1)
            ]
            for dr, dc in knight_moves:
                if row + dr == target_row and col + dc == target_col:
                    return True
        elif self.piece_type == PieceType.BISHOP:
            # Bishops move diagonally
            if abs(target_row - row) == abs(target_col - col):
                return self._can_move_to_position(board, target_pos, [(1, 1), (1, -1), (-1, 1), (-1, -1)])
        elif self.piece_type == PieceType.QUEEN:
            # Queens move in any direction
            if (target_row == row or target_col == col or 
                abs(target_row - row) == abs(target_col - col)):
                directions = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]
                return self._can_move_to_position(board, target_pos, directions)
        elif self.piece_type == PieceType.KING:
            # Kings move one square in any direction
            if abs(target_row - row) <= 1 and abs(target_col - col) <= 1:
                return True
        
        return False
    
    def _can_move_to_position(self, board: 'ChessBoard', target_pos: Tuple[int, int], directions: List[Tuple[int, int]]) -> bool:
        """Helper method to check if piece can move to target position along given directions"""
        row, col = self.position
        target_row, target_col = target_pos
        
        for dr, dc in directions:
            if (dr == 0 and target_col == col) or (dc == 0 and target_row == row) or \
               (dr != 0 and dc != 0 and abs(target_row - row) == abs(target_col - col)):
                # Check if target is in this direction
                if (target_row - row) * dr >= 0 and (target_col - col) * dc >= 0:
                    # Check if path is clear
                    current_row, current_col = row + dr, col + dc
                    while current_row != target_row or current_col != target_col:
                        if board.get_piece_at((current_row, current_col)) is not None:
                            return False
                        current_row += dr
                        current_col += dc
                    
                    # Check if target square is empty or contains opponent piece
                    target_piece = board.get_piece_at(target_pos)
                    return target_piece is None or target_piece.color != self.color
        
        return False
    
    def _get_pawn_moves(self, board: 'ChessBoard') -> List[Tuple[int, int]]:
        moves = []
        row, col = self.position
        direction = -1 if self.color == Color.WHITE else 1
        
        # Forward move
        new_row = row + direction
        if 0 <= new_row < BOARD_SIZE and board.get_piece_at((new_row, col)) is None:
            moves.append((new_row, col))
            
            # Double move from starting position
            if not self.has_moved:
                new_row2 = row + 2 * direction
                if 0 <= new_row2 < BOARD_SIZE and board.get_piece_at((new_row2, col)) is None:
                    moves.append((new_row2, col))
        
        # Diagonal captures
        for col_offset in [-1, 1]:
            new_col = col + col_offset
            if 0 <= new_col < BOARD_SIZE:
                new_row = row + direction
                if 0 <= new_row < BOARD_SIZE:
                    target_piece = board.get_piece_at((new_row, new_col))
                    if target_piece and target_piece.color != self.color:
                        moves.append((new_row, new_col))
                    
                    # En passant
                    if target_piece is None and board.en_passant_square == (new_row, new_col):
                        moves.append((new_row, new_col))
        
        return moves
    
    def _get_rook_moves(self, board: 'ChessBoard') -> List[Tuple[int, int]]:
        return self._get_line_moves(board, [(0, 1), (0, -1), (1, 0), (-1, 0)])
    
    def _get_knight_moves(self, board: 'ChessBoard') -> List[Tuple[int, int]]:
        moves = []
        row, col = self.position
        knight_moves = [
            (-2, -1), (-2, 1), (-1, -2), (-1, 2),
            (1, -2), (1, 2), (2, -1), (2, 1)
        ]
        
        for dr, dc in knight_moves:
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < BOARD_SIZE and 0 <= new_col < BOARD_SIZE:
                target_piece = board.get_piece_at((new_row, new_col))
                if target_piece is None or target_piece.color != self.color:
                    moves.append((new_row, new_col))
        
        return moves
    
    def _get_bishop_moves(self, board: 'ChessBoard') -> List[Tuple[int, int]]:
        return self._get_line_moves(board, [(1, 1), (1, -1), (-1, 1), (-1, -1)])
    
    def _get_queen_moves(self, board: 'ChessBoard') -> List[Tuple[int, int]]:
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]
        return self._get_line_moves(board, directions)
    
    def _get_king_moves(self, board: 'ChessBoard') -> List[Tuple[int, int]]:
        moves = []
        row, col = self.position
        
        # Regular king moves
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < BOARD_SIZE and 0 <= new_col < BOARD_SIZE:
                    target_piece = board.get_piece_at((new_row, new_col))
                    if target_piece is None or target_piece.color != self.color:
                        moves.append((new_row, new_col))
        
        # Castling
        if not self.has_moved and not board.is_in_check(self.color):
            # Kingside castling
            if board.can_castle_kingside(self.color):
                moves.append((row, col + 2))
            # Queenside castling
            if board.can_castle_queenside(self.color):
                moves.append((row, col - 2))
        
        return moves
    
    def _get_line_moves(self, board: 'ChessBoard', directions: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
        moves = []
        row, col = self.position
        
        for dr, dc in directions:
            for i in range(1, BOARD_SIZE):
                new_row, new_col = row + i * dr, col + i * dc
                if not (0 <= new_row < BOARD_SIZE and 0 <= new_col < BOARD_SIZE):
                    break
                
                target_piece = board.get_piece_at((new_row, new_col))
                if target_piece is None:
                    moves.append((new_row, new_col))
                elif target_piece.color != self.color:
                    moves.append((new_row, new_col))
                    break
                else:
                    break
        
        return moves

class Move:
    def __init__(self, piece: Piece, start_pos: Tuple[int, int], end_pos: Tuple[int, int], 
                 captured_piece: Optional[Piece] = None, is_castle: bool = False, 
                 is_en_passant: bool = False, promotion: Optional[PieceType] = None):
        self.piece = piece
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.captured_piece = captured_piece
        self.is_castle = is_castle
        self.is_en_passant = is_en_passant
        self.promotion = promotion
        self.piece_has_moved = piece.has_moved
        self.en_passant_square = None

class ChessBoard:
    def __init__(self):
        self.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.current_turn = Color.WHITE
        self.move_history = []
        self.en_passant_square = None
        self.castle_rights = {
            Color.WHITE: {"kingside": True, "queenside": True},
            Color.BLACK: {"kingside": True, "queenside": True}
        }
        self.initialize_board()
    
    def initialize_board(self):
        # Initialize pawns
        for col in range(BOARD_SIZE):
            self.board[1][col] = Piece(PieceType.PAWN, Color.BLACK, (1, col))
            self.board[6][col] = Piece(PieceType.PAWN, Color.WHITE, (6, col))
        
        # Initialize other pieces
        piece_order = [PieceType.ROOK, PieceType.KNIGHT, PieceType.BISHOP, PieceType.QUEEN,
                      PieceType.KING, PieceType.BISHOP, PieceType.KNIGHT, PieceType.ROOK]
        
        for col, piece_type in enumerate(piece_order):
            self.board[0][col] = Piece(piece_type, Color.BLACK, (0, col))
            self.board[7][col] = Piece(piece_type, Color.WHITE, (7, col))
    
    def get_piece_at(self, position: Tuple[int, int]) -> Optional[Piece]:
        row, col = position
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            return self.board[row][col]
        return None
    
    def make_move(self, move: Move) -> bool:
        start_row, start_col = move.start_pos
        end_row, end_col = move.end_pos
        
        # Store the move
        self.move_history.append(move)
        
        # Handle castling
        if move.is_castle:
            if end_col > start_col:  # Kingside
                rook = self.board[start_row][7]
                self.board[start_row][5] = rook
                self.board[start_row][7] = None
                rook.position = (start_row, 5)
            else:  # Queenside
                rook = self.board[start_row][0]
                self.board[start_row][3] = rook
                self.board[start_row][0] = None
                rook.position = (start_row, 3)
        
        # Handle en passant
        if move.is_en_passant:
            captured_row = start_row
            self.board[captured_row][end_col] = None
        
        # Move the piece
        piece = self.board[start_row][start_col]
        self.board[start_row][start_col] = None
        self.board[end_row][end_col] = piece
        piece.position = (end_row, end_col)
        piece.has_moved = True
        
        # Handle promotion
        if move.promotion:
            self.board[end_row][end_col] = Piece(move.promotion, piece.color, (end_row, end_col))
        
        # Update en passant square
        if piece.piece_type == PieceType.PAWN and abs(end_row - start_row) == 2:
            self.en_passant_square = ((start_row + end_row) // 2, start_col)
        else:
            self.en_passant_square = None
        
        # Update castle rights
        if piece.piece_type == PieceType.KING:
            self.castle_rights[piece.color]["kingside"] = False
            self.castle_rights[piece.color]["queenside"] = False
        elif piece.piece_type == PieceType.ROOK:
            if start_col == 0:
                self.castle_rights[piece.color]["queenside"] = False
            elif start_col == 7:
                self.castle_rights[piece.color]["kingside"] = False
        
        # Switch turns
        self.current_turn = Color.BLACK if self.current_turn == Color.WHITE else Color.WHITE
        
        return True
    
    def undo_move(self) -> bool:
        if not self.move_history:
            return False
        
        move = self.move_history.pop()
        start_row, start_col = move.start_pos
        end_row, end_col = move.end_pos
        
        # Restore the piece
        piece = self.board[end_row][end_col]
        self.board[start_row][start_col] = piece
        self.board[end_row][end_col] = None
        piece.position = (start_row, start_col)
        piece.has_moved = move.piece_has_moved
        
        # Restore captured piece
        if move.captured_piece:
            self.board[end_row][end_col] = move.captured_piece
        
        # Handle castling undo
        if move.is_castle:
            if end_col > start_col:  # Kingside
                rook = self.board[start_row][5]
                self.board[start_row][7] = rook
                self.board[start_row][5] = None
                rook.position = (start_row, 7)
            else:  # Queenside
                rook = self.board[start_row][3]
                self.board[start_row][0] = rook
                self.board[start_row][3] = None
                rook.position = (start_row, 0)
        
        # Handle en passant undo
        if move.is_en_passant:
            captured_row = start_row
            self.board[captured_row][end_col] = move.captured_piece
        
        # Restore en passant square
        if len(self.move_history) > 0:
            prev_move = self.move_history[-1]
            if prev_move.piece.piece_type == PieceType.PAWN and abs(prev_move.end_pos[0] - prev_move.start_pos[0]) == 2:
                self.en_passant_square = ((prev_move.start_pos[0] + prev_move.end_pos[0]) // 2, prev_move.start_pos[1])
            else:
                self.en_passant_square = None
        else:
            self.en_passant_square = None
        
        # Switch turns back
        self.current_turn = Color.BLACK if self.current_turn == Color.WHITE else Color.WHITE
        
        return True
    
    def is_in_check(self, color: Color) -> bool:
        # Find the king
        king_pos = None
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece.piece_type == PieceType.KING and piece.color == color:
                    king_pos = (row, col)
                    break
            if king_pos:
                break
        
        if not king_pos:
            return False
        
        # Check if any opponent piece can attack the king
        opponent_color = Color.BLACK if color == Color.WHITE else Color.WHITE
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece.color == opponent_color:
                    if piece.can_attack_position(self, king_pos):
                        return True
        
        return False
    
    def is_checkmate(self, color: Color) -> bool:
        if not self.is_in_check(color):
            return False
        
        # Check if any move can get out of check
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece.color == color:
                    valid_moves = piece.get_valid_moves(self)
                    for move_pos in valid_moves:
                        # Try the move
                        temp_board = copy.deepcopy(self)
                        temp_piece = temp_board.board[row][col]
                        temp_board.board[row][col] = None
                        temp_board.board[move_pos[0]][move_pos[1]] = temp_piece
                        temp_piece.position = move_pos
                        
                        if not temp_board.is_in_check(color):
                            return False
        
        return True
    
    def is_stalemate(self, color: Color) -> bool:
        if self.is_in_check(color):
            return False
        
        # Check if any move is possible
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece.color == color:
                    if piece.get_valid_moves(self):
                        return False
        
        return True
    
    def can_castle_kingside(self, color: Color) -> bool:
        if not self.castle_rights[color]["kingside"]:
            return False
        
        row = 0 if color == Color.BLACK else 7
        king = self.board[row][4]
        rook = self.board[row][7]
        
        if not king or not rook or king.piece_type != PieceType.KING or rook.piece_type != PieceType.ROOK:
            return False
        
        if king.has_moved or rook.has_moved:
            return False
        
        # Check if squares between king and rook are empty
        if self.board[row][5] or self.board[row][6]:
            return False
        
        # Check if king would pass through check
        if self.is_in_check(color):
            return False
        
        # Check if intermediate squares are under attack
        temp_board = copy.deepcopy(self)
        temp_board.board[row][5] = king
        temp_board.board[row][4] = None
        if temp_board.is_in_check(color):
            return False
        
        return True
    
    def can_castle_queenside(self, color: Color) -> bool:
        if not self.castle_rights[color]["queenside"]:
            return False
        
        row = 0 if color == Color.BLACK else 7
        king = self.board[row][4]
        rook = self.board[row][0]
        
        if not king or not rook or king.piece_type != PieceType.KING or rook.piece_type != PieceType.ROOK:
            return False
        
        if king.has_moved or rook.has_moved:
            return False
        
        # Check if squares between king and rook are empty
        if self.board[row][1] or self.board[row][2] or self.board[row][3]:
            return False
        
        # Check if king would pass through check
        if self.is_in_check(color):
            return False
        
        # Check if intermediate squares are under attack
        temp_board = copy.deepcopy(self)
        temp_board.board[row][3] = king
        temp_board.board[row][4] = None
        if temp_board.is_in_check(color):
            return False
        
        return True

class ChessGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE + 100))
        pygame.display.set_caption("Chess Game")
        self.clock = pygame.time.Clock()
        
        self.board = ChessBoard()
        self.selected_piece = None
        self.valid_moves = []
        self.game_over = False
        self.winner = None
        
        # Load sounds
        self.sounds = {}
        sound_files = {
            'move': 'sounds/move.wav',
            'capture': 'sounds/capture.wav',
            'check': 'sounds/check.wav',
            'castle': 'sounds/castle.wav',
            'promote': 'sounds/promote.wav',
            'game_over': 'sounds/game_over.wav'
        }
        
        for sound_name, sound_path in sound_files.items():
            if os.path.exists(sound_path):
                self.sounds[sound_name] = pygame.mixer.Sound(sound_path)
        
        # Load piece images
        self.piece_images = {}
        self.load_piece_images()
        
        # Font
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
    
    def load_piece_images(self):
        for piece_type in PieceType:
            for color in Color:
                piece = Piece(piece_type, color, (0, 0))
                image_path = piece.get_image_path()
                if os.path.exists(image_path):
                    image = pygame.image.load(image_path)
                    image = pygame.transform.scale(image, (SQUARE_SIZE, SQUARE_SIZE))
                    self.piece_images[f"{color.value}_{piece_type.value}"] = image
    
    def draw_board(self):
        # Draw squares
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                color = LIGHT_SQUARE if (row + col) % 2 == 0 else DARK_SQUARE
                pygame.draw.rect(self.screen, color, 
                               (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
        
        # Draw selected piece highlight
        if self.selected_piece:
            row, col = self.selected_piece.position
            pygame.draw.rect(self.screen, HIGHLIGHT,
                           (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE), 3)
        
        # Draw valid moves
        for move in self.valid_moves:
            row, col = move
            pygame.draw.circle(self.screen, MOVE_HINT,
                             (col * SQUARE_SIZE + SQUARE_SIZE // 2, 
                              row * SQUARE_SIZE + SQUARE_SIZE // 2), 10)
        
        # Draw pieces
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board.board[row][col]
                if piece:
                    image_key = f"{piece.color.value}_{piece.piece_type.value}"
                    if image_key in self.piece_images:
                        self.screen.blit(self.piece_images[image_key], 
                                       (col * SQUARE_SIZE, row * SQUARE_SIZE))
        
        # Draw check highlight
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board.board[row][col]
                if piece and piece.piece_type == PieceType.KING and self.board.is_in_check(piece.color):
                    pygame.draw.rect(self.screen, CHECK_HIGHLIGHT,
                                   (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE), 3)
    
    def draw_ui(self):
        # Draw turn indicator
        turn_text = f"Current Turn: {'White' if self.board.current_turn == Color.WHITE else 'Black'}"
        turn_surface = self.font.render(turn_text, True, BLACK)
        self.screen.blit(turn_surface, (10, WINDOW_SIZE + 10))
        
        # Draw buttons
        button_y = WINDOW_SIZE + 40
        
        # Reset button
        reset_rect = pygame.Rect(10, button_y, 100, 30)
        pygame.draw.rect(self.screen, (100, 100, 100), reset_rect)
        reset_text = self.small_font.render("Reset", True, WHITE)
        self.screen.blit(reset_text, (20, button_y + 5))
        
        # Undo button
        undo_rect = pygame.Rect(120, button_y, 100, 30)
        pygame.draw.rect(self.screen, (100, 100, 100), undo_rect)
        undo_text = self.small_font.render("Undo", True, WHITE)
        self.screen.blit(undo_text, (130, button_y + 5))
        
        # Game status
        if self.game_over:
            status_text = f"Game Over! {'White' if self.winner == Color.WHITE else 'Black'} wins!"
            if self.winner is None:
                status_text = "Game Over! Stalemate!"
            status_surface = self.font.render(status_text, True, (255, 0, 0))
            self.screen.blit(status_surface, (250, button_y))
        elif self.board.is_in_check(self.board.current_turn):
            status_text = "Check!"
            status_surface = self.font.render(status_text, True, (255, 0, 0))
            self.screen.blit(status_surface, (250, button_y))
    
    def handle_click(self, pos):
        x, y = pos
        
        # Check if click is on board
        if y < WINDOW_SIZE:
            col = x // SQUARE_SIZE
            row = y // SQUARE_SIZE
            
            if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
                clicked_piece = self.board.board[row][col]
                
                # Select piece
                if clicked_piece and clicked_piece.color == self.board.current_turn:
                    self.selected_piece = clicked_piece
                    self.valid_moves = clicked_piece.get_valid_moves(self.board)
                # Move piece
                elif self.selected_piece and (row, col) in self.valid_moves:
                    self.make_move(self.selected_piece, (row, col))
                    self.selected_piece = None
                    self.valid_moves = []
                # Deselect
                else:
                    self.selected_piece = None
                    self.valid_moves = []
        
        # Check button clicks
        elif y >= WINDOW_SIZE + 40 and y <= WINDOW_SIZE + 70:
            if 10 <= x <= 110:  # Reset button
                self.reset_game()
            elif 120 <= x <= 220:  # Undo button
                self.undo_move()
    
    def make_move(self, piece: Piece, end_pos: Tuple[int, int]):
        start_pos = piece.position
        captured_piece = self.board.get_piece_at(end_pos)
        
        # Check for castling
        is_castle = (piece.piece_type == PieceType.KING and 
                    abs(end_pos[1] - start_pos[1]) == 2)
        
        # Check for en passant
        is_en_passant = (piece.piece_type == PieceType.PAWN and 
                        start_pos[1] != end_pos[1] and captured_piece is None)
        
        # Check for promotion
        promotion = None
        if piece.piece_type == PieceType.PAWN:
            if (piece.color == Color.WHITE and end_pos[0] == 0) or \
               (piece.color == Color.BLACK and end_pos[0] == 7):
                promotion = PieceType.QUEEN  # Auto-promote to queen
        
        # Create move
        move = Move(piece, start_pos, end_pos, captured_piece, is_castle, is_en_passant, promotion)
        
        # Execute move
        if self.board.make_move(move):
            # Play sound
            if captured_piece:
                self.play_sound('capture')
            elif is_castle:
                self.play_sound('castle')
            elif promotion:
                self.play_sound('promote')
            else:
                self.play_sound('move')
            
            # Check for check/checkmate
            if self.board.is_in_check(self.board.current_turn):
                if 'check' in self.sounds:
                    self.play_sound('check')
                
                if self.board.is_checkmate(self.board.current_turn):
                    self.game_over = True
                    self.winner = Color.BLACK if self.board.current_turn == Color.WHITE else Color.WHITE
                    self.play_sound('game_over')
            elif self.board.is_stalemate(self.board.current_turn):
                self.game_over = True
                self.winner = None
                self.play_sound('game_over')
    
    def play_sound(self, sound_name: str):
        if sound_name in self.sounds:
            self.sounds[sound_name].play()
    
    def reset_game(self):
        self.board = ChessBoard()
        self.selected_piece = None
        self.valid_moves = []
        self.game_over = False
        self.winner = None
    
    def undo_move(self):
        if self.board.undo_move():
            self.selected_piece = None
            self.valid_moves = []
            self.game_over = False
            self.winner = None
    
    def run(self):
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self.handle_click(event.pos)
            
            # Draw everything
            self.screen.fill(WHITE)
            self.draw_board()
            self.draw_ui()
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = ChessGame()
    game.run()
