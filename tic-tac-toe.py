import pygame
import sys
import math
from copy import deepcopy

# Initialize Pygame
pygame.init()

# Constants
WIDTH = 800
HEIGHT = 900
LINE_WIDTH = 8
BOARD_ROWS = 3
BOARD_COLS = 3
SQUARE_SIZE = 200
CIRCLE_RADIUS = 60
CIRCLE_WIDTH = 15
CROSS_WIDTH = 25
SPACE = 55

# Colors (Modern palette)
BG_COLOR = (28, 28, 38)
LINE_COLOR = (50, 50, 70)
CIRCLE_COLOR = (88, 166, 255)
CROSS_COLOR = (255, 111, 97)
TEXT_COLOR = (220, 220, 235)
BUTTON_COLOR = (60, 60, 80)
BUTTON_HOVER = (80, 80, 100)
WIN_LINE_COLOR = (255, 215, 0)
STATS_BG = (40, 40, 55)

# Initialize screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Tic Tac Toe - Minimax AI')
screen.fill(BG_COLOR)

# Fonts
title_font = pygame.font.Font(None, 56)
stat_font = pygame.font.Font(None, 42)
button_font = pygame.font.Font(None, 38)
small_font = pygame.font.Font(None, 28)

# Game variables
board = [[0 for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
player = 1  # 1 for X (human), 2 for O (AI)
game_over = False
winner = None
winning_line = None
player_wins = 0
ai_wins = 0
draws = 0
first_player = 1  # Who plays first (alternates each game)

# Board offset (centered with space for stats)
BOARD_OFFSET_Y = 200


def draw_lines():
    """Draw the game board lines"""
    # Horizontal lines
    for i in range(1, BOARD_ROWS):
        pygame.draw.line(
            screen, 
            LINE_COLOR, 
            (0, i * SQUARE_SIZE + BOARD_OFFSET_Y), 
            (WIDTH, i * SQUARE_SIZE + BOARD_OFFSET_Y), 
            LINE_WIDTH
        )
    
    # Vertical lines
    for i in range(1, BOARD_COLS):
        pygame.draw.line(
            screen, 
            LINE_COLOR, 
            (i * SQUARE_SIZE + (WIDTH - 600) // 2, BOARD_OFFSET_Y), 
            (i * SQUARE_SIZE + (WIDTH - 600) // 2, BOARD_OFFSET_Y + 600), 
            LINE_WIDTH
        )


def draw_figures():
    """Draw X's and O's on the board"""
    offset_x = (WIDTH - 600) // 2
    
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            if board[row][col] == 1:  # Draw X
                pygame.draw.line(
                    screen, 
                    CROSS_COLOR, 
                    (col * SQUARE_SIZE + SPACE + offset_x, row * SQUARE_SIZE + SPACE + BOARD_OFFSET_Y),
                    (col * SQUARE_SIZE + SQUARE_SIZE - SPACE + offset_x, row * SQUARE_SIZE + SQUARE_SIZE - SPACE + BOARD_OFFSET_Y),
                    CROSS_WIDTH
                )
                pygame.draw.line(
                    screen, 
                    CROSS_COLOR, 
                    (col * SQUARE_SIZE + SPACE + offset_x, row * SQUARE_SIZE + SQUARE_SIZE - SPACE + BOARD_OFFSET_Y),
                    (col * SQUARE_SIZE + SQUARE_SIZE - SPACE + offset_x, row * SQUARE_SIZE + SPACE + BOARD_OFFSET_Y),
                    CROSS_WIDTH
                )
            elif board[row][col] == 2:  # Draw O
                pygame.draw.circle(
                    screen, 
                    CIRCLE_COLOR, 
                    (col * SQUARE_SIZE + SQUARE_SIZE // 2 + offset_x, row * SQUARE_SIZE + SQUARE_SIZE // 2 + BOARD_OFFSET_Y),
                    CIRCLE_RADIUS, 
                    CIRCLE_WIDTH
                )


def draw_stats():
    """Draw the statistics panel at the top"""
    # Background rectangle for stats
    pygame.draw.rect(screen, STATS_BG, (50, 20, WIDTH - 100, 150), border_radius=15)
    
    # Title
    title_text = title_font.render('TIC TAC TOE', True, TEXT_COLOR)
    title_rect = title_text.get_rect(center=(WIDTH // 2, 55))
    screen.blit(title_text, title_rect)
    
    # Stats
    stats_y = 110
    player_text = stat_font.render(f'You (X): {player_wins}', True, CROSS_COLOR)
    ai_text = stat_font.render(f'AI (O): {ai_wins}', True, CIRCLE_COLOR)
    draw_text = stat_font.render(f'Draws: {draws}', True, TEXT_COLOR)
    
    screen.blit(player_text, (80, stats_y))
    screen.blit(ai_text, (WIDTH - 250, stats_y))
    screen.blit(draw_text, (WIDTH // 2 - draw_text.get_width() // 2, stats_y))


def draw_status():
    """Draw game status messages"""
    if game_over:
        # Semi-transparent overlay
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BG_COLOR)
        screen.blit(overlay, (0, 0))
        
        # Result message
        if winner == 1:
            msg = "YOU WIN!"
            color = CROSS_COLOR
        elif winner == 2:
            msg = "AI WINS!"
            color = CIRCLE_COLOR
        else:
            msg = "DRAW!"
            color = TEXT_COLOR
        
        result_text = title_font.render(msg, True, color)
        result_rect = result_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
        screen.blit(result_text, result_rect)
        
        # Restart button
        draw_button("Play Again", WIDTH // 2, HEIGHT // 2 + 50, 200, 60)
    else:
        # Current turn indicator
        if player == 1:
            turn_text = small_font.render("Your turn (X)", True, CROSS_COLOR)
        else:
            turn_text = small_font.render("AI thinking... (O)", True, CIRCLE_COLOR)
        
        turn_rect = turn_text.get_rect(center=(WIDTH // 2, HEIGHT - 40))
        screen.blit(turn_text, turn_rect)


def draw_button(text, x, y, width, height):
    """Draw a button with hover effect"""
    mouse_pos = pygame.mouse.get_pos()
    button_rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
    
    # Check hover
    if button_rect.collidepoint(mouse_pos):
        color = BUTTON_HOVER
    else:
        color = BUTTON_COLOR
    
    pygame.draw.rect(screen, color, button_rect, border_radius=10)
    pygame.draw.rect(screen, TEXT_COLOR, button_rect, 3, border_radius=10)
    
    button_text = button_font.render(text, True, TEXT_COLOR)
    text_rect = button_text.get_rect(center=(x, y))
    screen.blit(button_text, text_rect)
    
    return button_rect


def mark_square(row, col, player):
    """Mark a square with the player's symbol"""
    board[row][col] = player


def available_square(row, col):
    """Check if a square is available"""
    return board[row][col] == 0


def is_board_full():
    """Check if the board is full"""
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            if board[row][col] == 0:
                return False
    return True


def check_win(player):
    """Check if a player has won and return winning line info"""
    # Vertical wins
    for col in range(BOARD_COLS):
        if board[0][col] == player and board[1][col] == player and board[2][col] == player:
            return True, ('vertical', col)
    
    # Horizontal wins
    for row in range(BOARD_ROWS):
        if board[row][0] == player and board[row][1] == player and board[row][2] == player:
            return True, ('horizontal', row)
    
    # Diagonal wins
    if board[0][0] == player and board[1][1] == player and board[2][2] == player:
        return True, ('diagonal', 'main')
    
    if board[0][2] == player and board[1][1] == player and board[2][0] == player:
        return True, ('diagonal', 'anti')
    
    return False, None


def draw_winning_line():
    """Draw a line through the winning combination"""
    if winning_line is None:
        return
    
    offset_x = (WIDTH - 600) // 2
    line_type, position = winning_line
    
    if line_type == 'horizontal':
        y = position * SQUARE_SIZE + SQUARE_SIZE // 2 + BOARD_OFFSET_Y
        pygame.draw.line(screen, WIN_LINE_COLOR, (offset_x + 20, y), (offset_x + 580, y), 15)
    elif line_type == 'vertical':
        x = position * SQUARE_SIZE + SQUARE_SIZE // 2 + offset_x
        pygame.draw.line(screen, WIN_LINE_COLOR, (x, BOARD_OFFSET_Y + 20), (x, BOARD_OFFSET_Y + 580), 15)
    elif line_type == 'diagonal':
        if position == 'main':
            pygame.draw.line(screen, WIN_LINE_COLOR, (offset_x + 40, BOARD_OFFSET_Y + 40), 
                           (offset_x + 560, BOARD_OFFSET_Y + 560), 15)
        else:
            pygame.draw.line(screen, WIN_LINE_COLOR, (offset_x + 560, BOARD_OFFSET_Y + 40), 
                           (offset_x + 40, BOARD_OFFSET_Y + 560), 15)


def get_empty_squares():
    """Get all empty squares on the board"""
    empty = []
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            if board[row][col] == 0:
                empty.append((row, col))
    return empty


def minimax(board_state, depth, is_maximizing, alpha, beta):
    """
    Minimax algorithm with alpha-beta pruning
    Returns the best score for the current player
    """
    # Check terminal states
    win_ai, _ = check_win(2)
    win_player, _ = check_win(1)
    
    if win_ai:
        return 10 - depth  # Prefer faster wins
    if win_player:
        return depth - 10  # Prefer slower losses
    if is_board_full():
        return 0
    
    if is_maximizing:
        # AI's turn (maximizing player)
        max_eval = -math.inf
        for row, col in get_empty_squares():
            board_state[row][col] = 2
            eval_score = minimax(board_state, depth + 1, False, alpha, beta)
            board_state[row][col] = 0
            max_eval = max(max_eval, eval_score)
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break  # Beta cutoff
        return max_eval
    else:
        # Player's turn (minimizing player)
        min_eval = math.inf
        for row, col in get_empty_squares():
            board_state[row][col] = 1
            eval_score = minimax(board_state, depth + 1, True, alpha, beta)
            board_state[row][col] = 0
            min_eval = min(min_eval, eval_score)
            beta = min(beta, eval_score)
            if beta <= alpha:
                break  # Alpha cutoff
        return min_eval


def best_move():
    """Find the best move for the AI using minimax"""
    best_score = -math.inf
    move = None
    
    for row, col in get_empty_squares():
        board[row][col] = 2
        score = minimax(board, 0, False, -math.inf, math.inf)
        board[row][col] = 0
        
        if score > best_score:
            best_score = score
            move = (row, col)
    
    return move


def restart_game():
    """Reset the game board"""
    global board, player, game_over, winner, winning_line, first_player
    board = [[0 for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
    game_over = False
    winner = None
    winning_line = None
    
    # Alternate who goes first
    first_player = 2 if first_player == 1 else 1
    player = first_player
    
    screen.fill(BG_COLOR)


# Main game loop
draw_lines()
draw_stats()

# AI makes first move if it goes first
ai_moved = False

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            mouseX = event.pos[0]
            mouseY = event.pos[1]
            
            offset_x = (WIDTH - 600) // 2
            
            # Only process clicks if it's player's turn
            if player == 1 and mouseY > BOARD_OFFSET_Y:
                clicked_row = (mouseY - BOARD_OFFSET_Y) // SQUARE_SIZE
                clicked_col = (mouseX - offset_x) // SQUARE_SIZE
                
                if 0 <= clicked_row < BOARD_ROWS and 0 <= clicked_col < BOARD_COLS:
                    if available_square(clicked_row, clicked_col):
                        mark_square(clicked_row, clicked_col, player)
                        
                        # Check for win
                        win, win_line = check_win(player)
                        if win:
                            game_over = True
                            winner = player
                            winning_line = win_line
                            player_wins += 1
                        elif is_board_full():
                            game_over = True
                            winner = 0
                            draws += 1
                        else:
                            player = 2  # Switch to AI
        
        if event.type == pygame.MOUSEBUTTONDOWN and game_over:
            mouseX = event.pos[0]
            mouseY = event.pos[1]
            button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 50 - 30, 200, 60)
            
            if button_rect.collidepoint((mouseX, mouseY)):
                restart_game()
                draw_lines()
                ai_moved = False
    
    # AI's turn
    if player == 2 and not game_over and not ai_moved:
        pygame.time.delay(500)  # Small delay for better UX
        move = best_move()
        if move:
            mark_square(move[0], move[1], player)
            
            # Check for win
            win, win_line = check_win(player)
            if win:
                game_over = True
                winner = player
                winning_line = win_line
                ai_wins += 1
            elif is_board_full():
                game_over = True
                winner = 0
                draws += 1
            else:
                player = 1  # Switch to player
        ai_moved = True
    
    if player == 1:
        ai_moved = False
    
    # Redraw everything
    screen.fill(BG_COLOR)
    draw_lines()
    draw_figures()
    draw_stats()
    draw_status()
    
    if game_over and winning_line:
        draw_winning_line()
    
    pygame.display.update()