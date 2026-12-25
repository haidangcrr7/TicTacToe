from abc import ABCMeta, abstractmethod
import random


class Counter:
    def __init__(self,string):
        self.label = string

    def __str__(self):
        return self.label


X = Counter("X")
O = Counter("O")

class Move:
    def __init__(self,row,col,counter):
        self.row = row
        self.col = col
        self.counter = counter

class Player(metaclass=ABCMeta):
    def __init__(self,board):
        self.board = board

    @property
    def counter(self):
        return self._counter

    @counter.setter
    def counter(self,value):
        self._counter = value
        
    @abstractmethod
    def get_move(self):
        pass

    def __str__(self):
        return self.__class__.__name__ + '[' + str(self.counter) + ']'

class HumanPlayer(Player):
    def __init__(self,board):
        super().__init__(board)

    def _get_user_input(self,prompt):
        invalid_input = True
        while invalid_input:
            print(prompt)
            user_input = input()
            if not user_input.isdigit():
                print("NOT VALID")
            elif int(user_input) < 0 or int(user_input) > 2:
                print("NOT  VALID")
            else:
                return int(user_input)

        return -1

    def get_move(self):
        while True:
            row = self._get_user_input("Vui long chon ten hang")
            col = self._get_user_input("Vui long chon ten cot")
        
            if self.board.is_empty_cells(row, col):
                return Move(row, col, self.counter)
            else:
                print("Invalid move. Please choose an empty cell.")

class ComputerPlayer(Player):
    def __init__(self,board):
        super().__init__(board)

    def get_move(self):
        row = random.randint(0, 2)
        col = random.randint(0, 2)
        while not self.board.is_empty_cells(row, col):
            row = random.randint(0, 2)
            col = random.randint(0, 2)
        return Move(row, col, self.counter)
    
 
class Board:

    def __init__(self):
        self.grid = [[' ' for _ in range(3)] for _ in range(3)]

    def __str__(self):
        board_str = ""
        for row in self.grid:
            board_str += "|".join(str(cell) for cell in row) + "\n"
        return board_str

    def is_empty_cells(self,row,col):
        return self.grid[row][col] == ' '


    def is_full(self):
        for row in range(0,3):
            for column in range(0,3):
                if self.grid[row][column] == ' ':
                    return False
        return True

    def add_move(self,move):
        self.grid[move.row][move.col] = move.counter

    def cell_contains(self,row,col, counter):
        return self.grid[row][col] == counter
    
    def check_for_winner(self,c):
        return  (
                ( self.cell_contains(0,0,c) and self.cell_contains(0,1,c) and  self.cell_contains(0,2,c)) or
                ( self.cell_contains(1,0,c) and  self.cell_contains(1,1,c) and  self.cell_contains(1,2,c)) or
                ( self.cell_contains(2,0,c) and  self.cell_contains(2,1,c) and  self.cell_contains(2,2,c)) or
                ( self.cell_contains(0,0,c) and self.cell_contains(1,1,c) and self.cell_contains(2,2,c)) or
                ( self.cell_contains(0,2,c) and self.cell_contains(1,1,c) and self.cell_contains(2,0,c)) or
                (self.cell_contains(0,0,c) and self.cell_contains(1,0,c) and self.cell_contains(2,0,c)) or
                (self.cell_contains(0,1,c) and self.cell_contains(1,1,c) and self.cell_contains(2,1,c)) or
                (self.cell_contains(0,2,c) and self.cell_contains(1,2,c) and self.cell_contains(2,2,c))
                )

class Game:
    def __init__(self):
        self.board = Board()
        self.human = HumanPlayer(self.board)
        self.computer = ComputerPlayer(self.board)
        self.next_player = None
        self.winner = None

    def select_player_counter(self):
        while True:
            print("Vui long chon quan co cua ban: ")
            user_input = input().upper()
            if user_input == "X":
                self.human.counter = X
                self.computer.counter = O
                break
            elif user_input == "O":
                self.human.counter = O
                self.computer.counter = X
                break
            else:
                print("Vui long nhap lai")

    def select_player_to_go_first(self):
        rd = random.randint(0,1)
        if rd == 0: 
            self.next_player = self.human
        else:
            self.next_player = self.computer
        

    def play(self):
        self.select_player_counter()
        self.select_player_to_go_first()
        while self.winner is None:
            if self.next_player == self.computer:
                print("Computer move")
                move = self.computer.get_move()
                self.board.add_move(move)
                print(self.board)
                if self.board.check_for_winner(self.computer.counter):
                    self.winner = self.computer
                    print("Winner is: ",self.winner)
                    break
                else:
                    self.next_player = self.human
            elif self.next_player == self.human:
                print('Your move')
                move = self.human.get_move()
                self.board.add_move(move)
                print(self.board)
                if self.board.check_for_winner(self.human.counter):
                    self.winner = self.human
                    print("Winner is: ", self.winner)
                    break
                else:
                    self.next_player = self.computer

            if self.winner is None:
                if self.board.is_full():
                    print("DRAW")
                    break

if __name__ == '__main__':
    game = Game()
    game.play()