from abc import ABCMeta, abstractmethod
import random


class Counter:
    def __init__(self, string):
        self.label = string

    def __str__(self):
        return self.label


X = Counter('X')
O = Counter('O')


class Move:
    def __init__(self, counter, x, y):
        self.x = x
        self.y = y
        self.counter = counter


class Player(metaclass=ABCMeta):
    def __init__(self, board):
        self.board = board
        self._counter = None

    @property
    def counter(self):
        return self._counter

    @counter.setter
    def counter(self, value):
        self._counter = value

    @abstractmethod
    def get_move(self):
        pass

    def __str__(self):
        return self.__class__.__name__ + '[' + str(self.counter) + ']'


class HumanPlayer(Player):
    def __init__(self, board):
        super().__init__(board)

    def _get_user_input(self, prompt):
        invalid_input = True
        while invalid_input:
            print(prompt)
            user_input = input()
            if not user_input.isdigit():
                print('Input must be a number')
            else:
                user_input_int = int(user_input)
                if user_input_int < 1 or user_input_int > 3:
                    print('Input must be a number in the range 1 to 3')
                else:
                    invalid_input = False

        return user_input_int - 1

    def get_move(self):
        while True:
            row = self._get_user_input('Please input the row: ')
            column = self._get_user_input('Please input the column: ')

            if self.board.is_empty_cell(row, column):
                return Move(self.counter, row, column)
            else:
                print('That position is not free')
                print('Please try again')


class ComputerPlayer(Player):
    def __init__(self, board):
        super().__init__(board)

    def randomly_select_cell(self):
        while True:
            row = random.randint(0, 2)
            column = random.randint(0, 2)
            if self.board.is_empty_cell(row, column):
                return Move(self.counter, row, column)

    def get_move(self):
        if self.board.is_empty_cell(1, 1):
            return Move(self.counter, 1, 1)
        elif self.board.is_empty_cell(0, 0):
            return Move(self.counter, 0, 0)
        elif self.board.is_empty_cell(2, 2):
            return Move(self.counter, 2, 2)
        elif self.board.is_empty_cell(0, 2):
            return Move(self.counter, 0, 2)
        elif self.board.is_empty_cell(2, 0):
            return Move(self.counter, 2, 0)
        else:
            return self.randomly_select_cell()


class Board:
    """The TicTacToe board"""

    def __init__(self):
        self.cells = [
            [' ', ' ', ' '],
            [' ', ' ', ' '],
            [' ', ' ', ' '],
        ]
        self.separator = '\n' + ('-' * 11) + '\n'

    def __str__(self):
        row1 = f' {self.cells[0][0]} | {self.cells[0][1]} | {self.cells[0][2]}'
        row2 = f' {self.cells[1][0]} | {self.cells[1][1]} | {self.cells[1][2]}'
        row3 = f' {self.cells[2][0]} | {self.cells[2][1]} | {self.cells[2][2]}'
        return row1 + self.separator + row2 + self.separator + row3

    def add_move(self, move):
        row = self.cells[move.x]
        row[move.y] = move.counter

    def is_empty_cell(self, row, column):
        return self.cells[row][column] == ' '

    def cell_contains(self, counter, row, column):
        return self.cells[row][column] == counter

    def is_full(self):
        for row in range(0, 3):
            for column in range(0, 3):
                if self.is_empty_cell(row, column):
                    return False
        return True

    def actions(self):
        ds = []
        for row in range(0,3):
            for column in range(0,3):
                if self.is_empty_cell(row,column):
                    ds.append((row,column))
        return ds

    def undo_move(self,row,col):
        self.cells[row][col] = " "


    def check_for_winner(self, c):
        return (
            # across the top
            (self.cell_contains(c, 0, 0) and self.cell_contains(c, 0, 1) and self.cell_contains(c, 0, 2)) or
            # across the middle
            (self.cell_contains(c, 1, 0) and self.cell_contains(c, 1, 1) and self.cell_contains(c, 1, 2)) or
            # across the bottom
            (self.cell_contains(c, 2, 0) and self.cell_contains(c, 2, 1) and self.cell_contains(c, 2, 2)) or
            # down the left side
            (self.cell_contains(c, 0, 0) and self.cell_contains(c, 1, 0) and self.cell_contains(c, 2, 0)) or
            # down the middle
            (self.cell_contains(c, 0, 1) and self.cell_contains(c, 1, 1) and self.cell_contains(c, 2, 1)) or
            # down the right side
            (self.cell_contains(c, 0, 2) and self.cell_contains(c, 1, 2) and self.cell_contains(c, 2, 2)) or
            # diagonal
            (self.cell_contains(c, 0, 0) and self.cell_contains(c, 1, 1) and self.cell_contains(c, 2, 2)) or
            # other diagonal
            (self.cell_contains(c, 0, 2) and self.cell_contains(c, 1, 1) and self.cell_contains(c, 2, 0))
        )

class MinimaxPlayer(Player):
    def __init__(self,board):
        super().__init__(board)

    def evaluate(self,depth):
        opponent = O if self.counter == X else X
        if self.board.check_for_winner(opponent):
            return depth-10
        elif self.board.check_for_winner(self.counter):
            return 10-depth
        elif self.board.is_full():
            return 0
        else:
            return None

    def minimax(self,is_maximizing,depth,alpha,beta):

        opponent = O if self.counter == X else X
        score = self.evaluate(depth)

        if score is not None:
            return score

        if is_maximizing:
            best_score = -float('inf')
            for row,col in self.board.actions():
                move = Move(self.counter,row,col)
                self.board.add_move(move)
                current_score = self.minimax(False,depth+1,alpha,beta)
                self.board.undo_move(row,col)
                best_score = max(current_score,best_score)
                alpha = max(best_score,alpha)
                if beta <= alpha:
                    break
            return best_score
        else:
            best_score = float('inf')
            for row,col in self.board.actions():
                move = Move(opponent,row,col)
                self.board.add_move(move)
                current_score = self.minimax(True,depth+1,alpha,beta)
                self.board.undo_move(row,col)
                best_score = min(current_score,best_score)
                beta = min(beta,best_score)
                if beta <= alpha:
                    break
            return best_score

    def get_move(self):
        best_score = -float('inf')
        best_row = None
        best_col = None
        for row, col in self.board.actions():
            move = Move(self.counter,row,col)
            self.board.add_move(move)
            score = self.minimax(False,0,-float('inf'),float('inf'))
            self.board.undo_move(row,col)
            if(score > best_score):
                best_score = score
                best_row = row
                best_col = col
        return Move(self.counter,best_row,best_col)      

class MediumPlayer(MinimaxPlayer):
    def get_move(self):
        if random.random() < 0.4:
            row,col = random.choice(self.board.actions())
            return Move(self.counter,row,col)
        return super().get_move()        


class QLearningPlayer(Player):
    def __init__(self,board,counter = None):
        super().__init__(board)
        self.q_table = {}
        self.counter = counter
        self.alpha = 0.1
        self.epsilon = 0.3
        self.gamma = 0.9

    def get_state(self):
        s = ""
        for row in range(0,3):
            for col in range(0,3):
                s += str(self.board.cells[row][col])
        return s

    def get_q_value(self,state,action):
        return self.q_table.get((state,action), 0.0)

    def get_move(self):
        state = self.get_state()
        if self.epsilon > random.random():
            row,col = random.choice(self.board.actions())
            return Move(self.counter,row,col)
        else:
            best_score = -float('inf')
            best_action = None
            for row,col in self.board.actions():
                action = (row,col)
                score = self.get_q_value(state,action)
                if(score > best_score):
                    best_score = score
                    best_action = action
            return Move(self.counter,best_action[0], best_action[1])

    def update(self,state,action,reward,next_state,next_actions,done):
        if done :
            max_next_q = 0.0
        else:
            max_next_q = max(self.get_q_value(next_state,a) for a in next_actions)

        old_q = self.get_q_value(state,action)
        target = reward + self.gamma * max_next_q
        self.q_table[(state,action)] = old_q + self.alpha * (target-old_q)

    def update_values(self,reward):
        r = 1
        for k in reversed(self.history):
            self.values[k] = self.values.get(k,0.0) + reward * (self.gamma ** (r-1))
            self.count[k] = self.count.get(k,0) + 1
            r += 1
        self.history = []

def train(episodes=100000):
    player_x = QLearningPlayer(None, X)
    player_o = QLearningPlayer(None, O)

    for _ in range(episodes):
        board = Board()
        player_x.board = board
        player_o.board = board
        current_player = player_x

        # Lưu nước đi gần nhất của từng người chơi trong ván hiện tại
        last_state = {player_x: None, player_o: None}
        last_action = {player_x: None, player_o: None}

        while True:
            opponent = player_o if current_player == player_x else player_x

            # 1. Lưu state TRƯỚC khi đánh và action vừa chọn
            state = current_player.get_state()
            move = current_player.get_move()
            action = (move.x, move.y)

            # Ghi nhớ lại cho người chơi hiện tại
            last_state[current_player] = state
            last_action[current_player] = action

            # 2. Đặt quân lên bàn cờ
            board.add_move(move)

            # 3. Kiểm tra kết quả và gọi update()
            if board.check_for_winner(current_player.counter):
                # Người vừa đánh thắng (+1)
                current_player.update(state, action, 1, None, [], True)
                # Phạt nước đi trước đó của đối thủ (-1)
                if last_state[opponent] is not None:
                    opponent.update(last_state[opponent], last_action[opponent], -1, None, [], True)
                break

            elif board.is_full():
                current_player.update(state, action, 0, None, [], True)
                if last_state[opponent] is not None:
                    opponent.update(last_state[opponent], last_action[opponent], 0, None, [], True)
                break

            else:
                if last_state[opponent] is not None:
                    next_state = opponent.get_state()
                    next_actions = board.actions()
                    opponent.update(
                        last_state[opponent],
                        last_action[opponent],
                        0,
                        next_state,
                        next_actions,
                        False,
                    )

            current_player = opponent

    player_x.epsilon = 0
    player_o.epsilon = 0
    return player_x, player_o



class Game:
    def __init__(self):
        self.board = Board()
        self.human = HumanPlayer(self.board)
        self.computer = None
        self.next_player = None
        self.winner = None

    def select_player_counter(self):
        counter = ''
        while counter not in ('X', 'O'):
            print('Do you want to be X or O?')
            counter = input().upper()
            if counter not in ('X', 'O'):
                print('Input must be X or O')

        if counter == 'X':
            self.human.counter = X
            self.computer.counter = O
        else:
            self.human.counter = O
            self.computer.counter = X

    def select_player_to_go_first(self):
        if random.randint(0, 1) == 0:
            self.next_player = self.human
        else:
            self.next_player = self.computer

    def play(self):
        print('Welcome to TicTacToe')
        self.select_difficulty()
        self.select_player_counter()
        self.select_player_to_go_first()
        print(self.next_player, 'will play first')

        while self.winner is None:
            if self.next_player == self.human:
                print(self.board)
                print('Your move')
                move = self.human.get_move()
                self.board.add_move(move)
                if self.board.check_for_winner(self.human.counter):
                    self.winner = self.human
                else:
                    self.next_player = self.computer
            else:
                print('Computer move')
                move = self.computer.get_move()
                self.board.add_move(move)
                if self.board.check_for_winner(self.computer.counter):
                    self.winner = self.computer
                else:
                    self.next_player = self.human

            if self.winner is not None:
                print('The winner is the ' + str(self.winner))
            elif self.board.is_full():
                print('Game is a Tie')
                break

        print(self.board)

    def select_difficulty(self):
        level = ''
        while level not in('1','2','3'):
            print("Choose difficulty: ")
            print("1. EASY")
            print("2. MEDIUM")
            print("3. HARD")
            level = input("Enter 1,2, or 3: ").strip()
            if level not in('1','2','3'):
                print("Input must be 1,2, pr 3")

        if level == '1':
            self.computer = ComputerPlayer(self.board)
        elif level == '2':
            self.computer = MediumPlayer(self.board)
        else:
            self.computer = MinimaxPlayer(self.board)

def main():
    game = Game()
    game.play()


if __name__ == '__main__':
    print("Đang train...")
    ai_x, ai_o = train(20000)
    print("Train xong!")
    print("Số cặp (state, action) X học được:", len(ai_x.q_table))
    print("Số cặp (state, action) O học được:", len(ai_o.q_table))

    while True:
        game = Game()
        game.human.counter = X
        game.computer = ai_o
        game.computer.board = game.board
        game.computer.counter = O 
        game.next_player = game.human

        while game.winner is None:
            print(game.board)
            if game.next_player == game.human:
                print('Your move')
                move = game.human.get_move()
                game.board.add_move(move)
                if game.board.check_for_winner(game.human.counter):
                    game.winner = game.human
                else:
                    game.next_player = game.computer
            else:
                print('RL AI move')
                move = game.computer.get_move()
                game.board.add_move(move)
                if game.board.check_for_winner(game.computer.counter):
                    game.winner = game.computer
                else:
                    game.next_player = game.human

            if game.winner is not None:
                print('The winner is the ' + str(game.winner))
            elif game.board.is_full():
                print('Game is a Tie')
                break

        print(game.board)

        choice = input("Play again? (y/n): ").strip().lower()
        if choice == 'n':
            print('Thanks for playing')
            break