import sys
import pygame
from tictactoe import Board, Move, X, O, ComputerPlayer, MediumPlayer, MinimaxPlayer, train
# Cấu hình kích thước & màu sắc
WIDTH, HEIGHT = 450, 520  # 450x450 cho bàn cờ, 70px bên dưới để hiện thông báo
GRID_SIZE = 450
CELL_SIZE = GRID_SIZE // 3
LINE_WIDTH = 6

BG_COLOR = (28, 170, 156)
LINE_COLOR = (23, 145, 135)
X_COLOR = (84, 84, 84)
O_COLOR = (242, 235, 211)
TEXT_COLOR = (255, 255, 255)


class TicTacToeGUI:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('Tic-Tac-Toe AI')
        self.font = pygame.font.SysFont(None, 36)
        self.clock = pygame.time.Clock()
        print("Đang train RL AI...")
        self.ai_x, self.ai_o = train(20000)
        print("Train xong!")

        self.reset_game()

    def reset_game(self):
        self.board = Board()
        self.human_counter = X
        self.computer = self.ai_o
        self.computer.board = self.board
        self.computer.counter = O
        self.computer.history = []  # Xóa lịch sử ván cũ
        self.is_human_turn = True
        self.game_over = False
        self.status_text = 'Your turn (X) vs RL AI (O)'

    def draw_board(self):
        self.screen.fill(BG_COLOR)

        # Vẽ lưới 3x3
        for i in range(1, 3):
            pygame.draw.line(self.screen, LINE_COLOR, (0, i * CELL_SIZE), (GRID_SIZE, i * CELL_SIZE), LINE_WIDTH)
            pygame.draw.line(self.screen, LINE_COLOR, (i * CELL_SIZE, 0), (i * CELL_SIZE, GRID_SIZE), LINE_WIDTH)

        # Vẽ các quân X, O đã có trên self.board.cells
        for row in range(3):
            for col in range(3):
                cell = self.board.cells[row][col]
                cx = col * CELL_SIZE + CELL_SIZE // 2
                cy = row * CELL_SIZE + CELL_SIZE // 2

                if cell == X:
                    offset = CELL_SIZE // 3
                    pygame.draw.line(self.screen, X_COLOR, (cx - offset, cy - offset), (cx + offset, cy + offset), 10)
                    pygame.draw.line(self.screen, X_COLOR, (cx + offset, cy - offset), (cx - offset, cy + offset), 10)
                elif cell == O:
                    pygame.draw.circle(self.screen, O_COLOR, (cx, cy), CELL_SIZE // 3, 10)

        # Vẽ dòng trạng thái bên dưới
        text_surf = self.font.render(self.status_text, True, TEXT_COLOR)
        text_rect = text_surf.get_rect(center=(WIDTH // 2, GRID_SIZE + 35))
        self.screen.blit(text_surf, text_rect)

        pygame.display.update()

    def check_game_end(self):
        if self.board.check_for_winner(self.human_counter):
            self.status_text = 'You win! Press R to restart'
            self.game_over = True
        elif self.board.check_for_winner(self.computer.counter):
            self.status_text = 'AI wins! Press R to restart'
            self.game_over = True
        elif self.board.is_full():
            self.status_text = 'Tie! Press R to restart'
            self.game_over = True

    def handle_click(self, pos):
        if self.game_over or not self.is_human_turn:
            return

        x, y = pos
        if y >= GRID_SIZE:  # Click vào vùng chữ bên dưới bàn cờ
            return

        row = y // CELL_SIZE
        col = x // CELL_SIZE

        if self.board.is_empty_cell(row, col):
            self.board.add_move(Move(self.human_counter, row, col))
            self.is_human_turn = False
            self.status_text = 'AI thinking...'
            self.check_game_end()

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.reset_game()

            self.draw_board()

            # Lượt của AI
            if not self.game_over and not self.is_human_turn:
                pygame.time.wait(250)  # Nghỉ nhẹ 0.25s cho cảm giác tự nhiên
                ai_move = self.computer.get_move()
                self.board.add_move(ai_move)
                self.is_human_turn = True
                self.status_text = 'Your turn (X)'
                self.check_game_end()

            self.clock.tick(60)


if __name__ == '__main__':
    TicTacToeGUI().run()