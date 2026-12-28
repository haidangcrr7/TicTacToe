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
    while True:
        main()

        while True:
            choice = input("Play again? (y/n): ").strip().lower()
            if choice in ('y','n'):
                break
            print("please enter y or n")

        if choice == 'n':
            print('Thanks for playing')
            break