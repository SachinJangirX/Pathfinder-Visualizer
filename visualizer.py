import pygame
from queue import PriorityQueue
import random

WIDTH = 800  # width of the window
WIN = pygame.display.set_mode((WIDTH, WIDTH))  # creating a window (square)
pygame.display.set_caption("Pathfinding Algorithm Visualizer")

# --- Colors ---
RED = (255, 0, 0)
GREEN = (0, 255, 0)
ORANGE = (255, 165, 0)  # Start Node
TURQUOISE = (64, 224, 208)  # End Node
WHITE = (255, 255, 255)  # Empty Node
BLACK = (0, 0, 0)  # Wall Node
PURPLE = (128, 0, 128)  # Path Node
GREY = (128, 128, 128)  # Grid Lines
CYAN = (0, 255, 255)  # Open Set Node
ROSE = (255, 105, 180)  # Closed Set Node


class Node:
    def __init__(self, row, col, width, total_rows):
        self.row = row
        self.col = col
        self.width = width
        self.total_rows = total_rows
        # Correctly map (col, row) to (x, y) coordinates
        self.x = col * width
        self.y = row * width
        self.color = WHITE
        self.neighbors = []

    def get_pos(self):
        return self.row, self.col

    # method to check the state of the node
    def is_closed(self):
        return self.color == ROSE

    def is_open(self):
        return self.color == CYAN

    def is_wall(self):
        return self.color == BLACK

    def is_start(self):
        return self.color == ORANGE

    def is_end(self):
        return self.color == TURQUOISE

    # method to change the state of the node
    def reset(self):
        self.color = WHITE

    def make_start(self):
        self.color = ORANGE

    def make_close(self):
        self.color = ROSE

    def make_open(self):
        self.color = CYAN

    def make_wall(self):
        self.color = BLACK

    def make_end(self):
        self.color = TURQUOISE

    def make_path(self):
        self.color = PURPLE

    def draw(self, win):
        pygame.draw.rect(win, self.color, (self.x, self.y, self.width, self.width))

    def update_neighbours(self, grid):
        self.neighbors = []
        # DOWN
        if self.row < self.total_rows - 1 and not grid[self.row + 1][self.col].is_wall():
            self.neighbors.append(grid[self.row + 1][self.col])
        # UP
        if self.row > 0 and not grid[self.row - 1][self.col].is_wall():
            self.neighbors.append(grid[self.row - 1][self.col])
        # RIGHT
        if self.col < self.total_rows - 1 and not grid[self.row][self.col + 1].is_wall():
            self.neighbors.append(grid[self.row][self.col + 1])
        # LEFT
        if self.col > 0 and not grid[self.row][self.col - 1].is_wall():
            self.neighbors.append(grid[self.row][self.col - 1])
    
    # Allows for comparing two Node objects
    def __lt__(self, other):
        return False


# HELPER FUNCTIONS
def make_grid(rows, width):
    grid = []
    gap = width // rows
    for i in range(rows):
        grid.append([])
        for j in range(rows):
            node = Node(i, j, gap, rows)
            grid[i].append(node)
    return grid


def draw_grid_lines(win, rows, width):
    gap = width // rows
    for i in range(rows):
        # draw horizontal lines
        pygame.draw.line(win, GREY, (0, i * gap), (width, i * gap))
        for j in range(rows):
            # draw vertical lines
            pygame.draw.line(win, GREY, (j * gap, 0), (j * gap, width))


def draw(win, grid, rows, width):
    # MAIN DRAWING FUNCTION GET CALLED IN THE LOOP
    win.fill(WHITE)
    # Draw all the nodes in the grid
    for row in grid:
        for node in row:
            node.draw(win)
    draw_grid_lines(win, rows, width)
    pygame.display.update()  # update the display with what we have drawn


def get_clicked_pos(pos, rows, width):
    # convert mouse pixel coordinates to grid row/col coordinates
    gap = width // rows
    x, y = pos
    row = y // gap
    col = x // gap
    # Return the calculated grid position
    return row, col


def h(p1, p2):
    # calculates the manhattan distance heuristic
    x1, y1 = p1
    x2, y2 = p2
    return abs(x1 - x2) + abs(y1 - y2)


def reconstruct_path(came_from, current, draw):
    while current in came_from:
        current = came_from[current]
        current.make_path()
        draw()


def algorithm(draw, grid, start, end):
    count = 0
    open_set = PriorityQueue()
    open_set.put((0, count, start))
    came_from = {}
    g_score = {node: float("inf") for row in grid for node in row}
    g_score[start] = 0
    f_score = {node: float("inf") for row in grid for node in row}
    f_score[start] = h(start.get_pos(), end.get_pos())
    open_set_hash = {start}

    while not open_set.empty():
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()

        current = open_set.get()[2]
        open_set_hash.remove(current)

        if current == end:
            reconstruct_path(came_from, end, draw)
            end.make_end()
            start.make_start()
            return True

        for neighbor in current.neighbors:
            temp_g_score = g_score[current] + 1
            if temp_g_score < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = temp_g_score
                f_score[neighbor] = temp_g_score + h(neighbor.get_pos(), end.get_pos())
                if neighbor not in open_set_hash:
                    count += 1
                    open_set.put((f_score[neighbor], count, neighbor))
                    open_set_hash.add(neighbor)
                    neighbor.make_open()

        draw()

        if current != start:
            # Corrected method name from make_closed to make_close
            current.make_close()
    return False


import random # Make sure to add this import at the top of your file

def main(win, width):
    ROWS = 50
    grid = None
    
    # Loop until a solvable maze is generated
    while True:
        grid = make_grid(ROWS, width)
        start_node = None
        end_node = None

        # 1. Randomly generate walls
        # The probability (0.25) determines the density of walls.
        # changing to 0.3 or 0.4 for denser mazes.
        for row in grid:
            for node in row:
                if random.random() < 0.4:
                    node.make_wall()

        # 2. Randomly place Start and End nodes, ensuring they are not walls
        while start_node is None or start_node.is_wall():
            r, c = random.randint(0, ROWS - 1), random.randint(0, ROWS - 1)
            start_node = grid[r][c]
        start_node.make_start()

        while end_node is None or end_node.is_wall() or end_node == start_node:
            r, c = random.randint(0, ROWS - 1), random.randint(0, ROWS - 1)
            end_node = grid[r][c]
        end_node.make_end()

        # Update neighbors for all nodes after setting walls
        for row in grid:
            for node in row:
                node.update_neighbours(grid)

        # 3. Try to solve the maze. If solvable, break the loop.
        if algorithm(lambda: draw(win, grid, ROWS, width), grid, start_node, end_node):
            break

    # Keep the window open to display the solved maze
    run = True
    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

    pygame.quit()

# RUN THE MAIN FUNCTION WHEN THE SCRIPT IS EXECUTED
if __name__ == "__main__":
    main(WIN, WIDTH)