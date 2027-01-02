import random
from abc import ABCMeta, abstractmethod
from collections import deque

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim


class Counter:
    def __init__(self, string):
        self.label = string

    def __str__(self):
        return self.label


X = Counter("X")
O = Counter("O")


class Move:
    def __init__(self, row, col, counter):
        self.row = row
        self.col = col
        self.counter = counter


class Player(metaclass=ABCMeta):
    def __init__(self, board):
        self.board = board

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
        return self.__class__.__name__ + "[" + str(self.counter) + "]"


class HumanPlayer(Player):
    def __init__(self, board):
        super().__init__(board)

    def _get_user_input(self, prompt):
        while True:
            print(prompt)
            user_input = input()
            if not user_input.isdigit():
                print("NOT VALID")
            elif int(user_input) < 0 or int(user_input) > 2:
                print("NOT VALID")
            else:
                return int(user_input)

    def get_move(self):
        while True:
            row = self._get_user_input("Vui long chon hang (0-2):")
            col = self._get_user_input("Vui long chon cot (0-2):")
            if self.board.is_empty_cells(row, col):
                return Move(row, col, self.counter)
            else:
                print("Invalid move. Please choose an empty cell.")


class ComputerPlayer(Player):
    def __init__(self, board):
        super().__init__(board)

    def get_move(self):
        row, col = random.choice(self.board.actions())
        return Move(row, col, self.counter)


class Board:
    def __init__(self):
        self.grid = [[" " for _ in range(3)] for _ in range(3)]

    def __str__(self):
        board_str = ""
        for row in self.grid:
            board_str += "|".join(str(cell) for cell in row) + "\n"
        return board_str

    def is_empty_cells(self, row, col):
        return self.grid[row][col] == " "

    def is_full(self):
        for row in range(3):
            for col in range(3):
                if self.grid[row][col] == " ":
                    return False
        return True

    def add_move(self, move):
        self.grid[move.row][move.col] = move.counter

    def cell_contains(self, row, col, counter):
        return self.grid[row][col] == counter

    def actions(self):
        return [(r, c) for r in range(3) for c in range(3) if self.grid[r][c] == " "]

    def check_for_winner(self, c):
        return (
            (self.cell_contains(0, 0, c) and self.cell_contains(0, 1, c) and self.cell_contains(0, 2, c))
            or (self.cell_contains(1, 0, c) and self.cell_contains(1, 1, c) and self.cell_contains(1, 2, c))
            or (self.cell_contains(2, 0, c) and self.cell_contains(2, 1, c) and self.cell_contains(2, 2, c))
            or (self.cell_contains(0, 0, c) and self.cell_contains(1, 1, c) and self.cell_contains(2, 2, c))
            or (self.cell_contains(0, 2, c) and self.cell_contains(1, 1, c) and self.cell_contains(2, 0, c))
            or (self.cell_contains(0, 0, c) and self.cell_contains(1, 0, c) and self.cell_contains(2, 0, c))
            or (self.cell_contains(0, 1, c) and self.cell_contains(1, 1, c) and self.cell_contains(2, 1, c))
            or (self.cell_contains(0, 2, c) and self.cell_contains(1, 2, c) and self.cell_contains(2, 2, c))
        )


# ==================== Q-LEARNING (TABULAR) ====================

class QLearningPlayer(Player):
    def __init__(self, board, counter=None):
        super().__init__(board)
        self.counter = counter
        self.q_table = {}
        self.alpha = 0.3
        self.gamma = 0.9
        self.epsilon = 0.5

    def get_state(self):
        state_str = ""
        for row in range(3):
            for col in range(3):
                state_str += str(self.board.grid[row][col])
        return state_str

    def get_q_value(self, state, action):
        return self.q_table.get((state, action), 0.0)

    def get_move(self):
        valid_actions = self.board.actions()
        if random.random() < self.epsilon:
            row, col = random.choice(valid_actions)
            return Move(row, col, self.counter)

        state = self.get_state()
        best_score = -float("inf")
        best_action = None
        for row, col in valid_actions:
            current_score = self.get_q_value(state, (row, col))
            if current_score > best_score:
                best_score = current_score
                best_action = (row, col)

        return Move(best_action[0], best_action[1], self.counter)

    def update(self, state, action, reward, next_state, next_actions, done):
        if done:
            max_next_q = 0.0
        else:
            max_next_q = max(self.get_q_value(next_state, a) for a in next_actions)

        old_q = self.get_q_value(state, action)
        td_error = reward + self.gamma * max_next_q - old_q
        self.q_table[(state, action)] = old_q + self.alpha * td_error


def train_q_learning(episodes=100000):
    player_x = QLearningPlayer(None, X)
    player_o = QLearningPlayer(None, O)

    for _ in range(episodes):
        board = Board()
        player_x.board = board
        player_o.board = board
        last_state = {player_x: None, player_o: None}
        last_action = {player_x: None, player_o: None}
        current_player = player_x

        while True:
            opponent = player_o if current_player == player_x else player_x
            state = current_player.get_state()
            move = current_player.get_move()
            action = (move.row, move.col)

            last_state[current_player] = state
            last_action[current_player] = action
            board.add_move(move)

            if board.check_for_winner(current_player.counter):
                current_player.update(state, action, 1, None, [], True)
                if last_action[opponent] is not None:
                    opponent.update(last_state[opponent], last_action[opponent], -1, None, [], True)
                break
            elif board.is_full():
                current_player.update(state, action, 0, None, [], True)
                if last_action[opponent] is not None:
                    opponent.update(last_state[opponent], last_action[opponent], 0, None, [], True)
                break
            else:
                if last_action[opponent] is not None:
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

    player_x.epsilon = 0.0
    player_o.epsilon = 0.0
    return player_x, player_o


# ==================== DEEP Q-NETWORK (PYTORCH) ====================

class QNetwork(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(9, 64),
            nn.ReLU(),
            nn.Linear(64, 64),
            nn.ReLU(),
            nn.Linear(64, 9),
        )

    def forward(self, x):
        return self.net(x)


class ReplayBuffer:
    def __init__(self, capacity=10000):
        self.buffer = deque(maxlen=capacity)

    def push(self, state, action, reward, next_state, done):
        self.buffer.append((state, action, reward, next_state, done))

    def sample(self, batch_size):
        indices = np.random.choice(len(self.buffer), batch_size, replace=False)
        states, actions, rewards, next_states, dones = zip(*[self.buffer[idx] for idx in indices])
        return (
            np.array(states, dtype=np.float32),
            np.array(actions, dtype=np.int64),
            np.array(rewards, dtype=np.float32),
            np.array(next_states, dtype=np.float32),
            np.array(dones, dtype=np.float32),
        )

    def __len__(self):
        return len(self.buffer)


class DQNPlayer(Player):
    def __init__(self, board, counter=None, model=None, target_model=None, buffer=None):
        super().__init__(board)
        self.counter = counter

        self.model = model if model is not None else QNetwork()
        self.target_model = target_model if target_model is not None else QNetwork()
        self.target_model.load_state_dict(self.model.state_dict())

        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        self.loss_fn = nn.MSELoss()
        self.buffer = buffer if buffer is not None else ReplayBuffer()

        self.gamma = 0.99
        self.epsilon = 1.0
        self.epsilon_min = 0.05
        self.epsilon_decay = 0.9995
        self.batch_size = 64

    def encode_state(self):
        state = []
        for row in range(3):
            for col in range(3):
                cell = self.board.grid[row][col]
                if cell == " ":
                    state.append(0.0)
                elif cell == self.counter:
                    state.append(1.0)
                else:
                    state.append(-1.0)
        return np.array(state, dtype=np.float32)

    def get_move(self):
        valid_actions = self.board.actions()

        if random.random() < self.epsilon:
            row, col = random.choice(valid_actions)
            return Move(row, col, self.counter)

        state = self.encode_state()
        state_tensor = torch.tensor(state, dtype=torch.float32).unsqueeze(0)

        with torch.no_grad():
            q_values = self.model(state_tensor).squeeze(0)

        max_q = -float("inf")
        best_action = None
        for row, col in valid_actions:
            if q_values[row * 3 + col] > max_q:
                max_q = q_values[row * 3 + col]
                best_action = (row, col)

        if best_action is None:
            row, col = random.choice(valid_actions)
            return Move(row, col, self.counter)
        return Move(best_action[0], best_action[1], self.counter)

    def train_step(self):
        if len(self.buffer) < self.batch_size:
            return

        states, actions, rewards, next_states, dones = self.buffer.sample(self.batch_size)

        states_t = torch.tensor(states, dtype=torch.float32)
        actions_t = torch.tensor(actions, dtype=torch.long).unsqueeze(1)
        rewards_t = torch.tensor(rewards, dtype=torch.float32)
        next_states_t = torch.tensor(next_states, dtype=torch.float32)
        dones_t = torch.tensor(dones, dtype=torch.float32)

        current_q = self.model(states_t).gather(1, actions_t).squeeze(1)

        with torch.no_grad():
            max_next_q = self.target_model(next_states_t).max(1)[0]
            target_q = rewards_t + (self.gamma * max_next_q * (1.0 - dones_t))

        loss = self.loss_fn(current_q, target_q)
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

    def update_target(self):
        self.target_model.load_state_dict(self.model.state_dict())

    def decay_epsilon(self):
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)


def train_dqn(episodes=5000, target_update_freq=200):
    shared_model = QNetwork()
    shared_target = QNetwork()
    shared_buffer = ReplayBuffer()

    player_x = DQNPlayer(None, X, shared_model, shared_target, shared_buffer)
    player_o = DQNPlayer(None, O, shared_model, shared_target, shared_buffer)
    zero_state = np.zeros(9, dtype=np.float32)

    for ep in range(episodes):
        board = Board()
        player_x.board = board
        player_o.board = board
        current_player = player_x

        last_state = {player_x: None, player_o: None}
        last_action = {player_x: None, player_o: None}

        while True:
            opponent = player_o if current_player == player_x else player_x
            state = current_player.encode_state()
            move = current_player.get_move()
            action_idx = move.row * 3 + move.col

            last_state[current_player] = state
            last_action[current_player] = action_idx
            board.add_move(move)

            if board.check_for_winner(current_player.counter):
                shared_buffer.push(state, action_idx, 1.0, zero_state, True)
                if last_state[opponent] is not None:
                    shared_buffer.push(last_state[opponent], last_action[opponent], -1.0, zero_state, True)
                current_player.train_step()
                break
            elif board.is_full():
                shared_buffer.push(state, action_idx, 0.0, zero_state, True)
                if last_state[opponent] is not None:
                    shared_buffer.push(last_state[opponent], last_action[opponent], 0.0, zero_state, True)
                current_player.train_step()
                break
            else:
                if last_state[opponent] is not None:
                    next_state = opponent.encode_state()
                    shared_buffer.push(last_state[opponent], last_action[opponent], 0.0, next_state, False)
                    opponent.train_step()

            current_player = opponent

        player_x.decay_epsilon()
        player_o.epsilon = player_x.epsilon

        if (ep + 1) % target_update_freq == 0:
            player_x.update_target()

        if (ep + 1) % 1000 == 0:
            print(f"Episode {ep + 1}/{episodes} | epsilon = {player_x.epsilon:.3f}")

    player_x.epsilon = 0.0
    player_o.epsilon = 0.0
    return player_x, player_o


# ==================== GAME ====================

class Game:
    def __init__(self, computer_player=None):
        self.board = Board()
        self.human = HumanPlayer(self.board)
        if computer_player is not None:
            self.computer = computer_player
            self.computer.board = self.board
        else:
            self.computer = ComputerPlayer(self.board)
        self.next_player = None
        self.winner = None

    def select_player_counter(self):
        while True:
            print("Vui long chon quan co cua ban (X/O):")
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
        self.next_player = self.human if random.randint(0, 1) == 0 else self.computer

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
                    print("Winner is:", self.winner)
                    break
                self.next_player = self.human
            else:
                print("Your move")
                move = self.human.get_move()
                self.board.add_move(move)
                print(self.board)
                if self.board.check_for_winner(self.human.counter):
                    self.winner = self.human
                    print("Winner is:", self.winner)
                    break
                self.next_player = self.computer

            if self.winner is None and self.board.is_full():
                print("DRAW")
                break


if __name__ == "__main__":
    print("Dang huan luyen DQN...")
    ai_x, ai_o = train_dqn(episodes=5000)

    # Co the choi nhieu van ma khong can train lai
    while True:
        game = Game(computer_player=ai_o)
        game.play()
        if input("Choi lai? (y/n): ").lower() != "y":
            break
