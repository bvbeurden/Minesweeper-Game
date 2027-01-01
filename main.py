import pygame
import random
pygame.init()

############ CHANGE THESE VARIABLES FOR DIFFERENT GAME DIFFICULTY ###################
ROWS = 25
COLS = 20
NR_OF_MINES = ROWS * COLS // 10
#####################################################################################

SQUARE_SIZE = 25
MENU_HEIGHT = SQUARE_SIZE * 3

BG_COLOR = (200, 200, 200)
SELECTED_COLOR = (170, 170, 170)
SELECTED_COLOR_EMPTY = (180, 180, 180)
LINE_COLOR = (120, 120, 120)
FONT_COLOR = (0, 0, 255)
FONT = pygame.font.SysFont("Helvetica", SQUARE_SIZE // 2, bold=True)
GO_FONT = pygame.font.SysFont("Helvetica", int(SQUARE_SIZE * 0.8), bold=True)
win = pygame.display.set_mode((COLS * SQUARE_SIZE,MENU_HEIGHT + ROWS * SQUARE_SIZE))
pygame.display.set_caption("Minesweeper")

mine_img = pygame.image.load("Minesweeper-Game/images/mine.png")
mine_img = pygame.transform.scale(mine_img, (int(SQUARE_SIZE * 0.8), int(SQUARE_SIZE * 0.8)))
mine_img_menu = pygame.transform.scale(mine_img, (int(SQUARE_SIZE * 1.2), int(SQUARE_SIZE * 1.2)))

flag_img = pygame.image.load("Minesweeper-Game/images/flag.png")
flag_img = pygame.transform.scale(flag_img, (int(SQUARE_SIZE * 0.8), int(SQUARE_SIZE * 0.8)))
flag_img_menu = pygame.transform.scale(flag_img, (int(SQUARE_SIZE * 1.5), int(SQUARE_SIZE * 1.5)))

class Square():
    def __init__(self, row: int, col: int):
        self.row = row
        self.col = col
        self.x = col * SQUARE_SIZE
        self.y = row * SQUARE_SIZE

        self.value = 0
        self.visible = False
        self.flag = False

    def draw_text(self, win, text: str, color: tuple):
        text = FONT.render(text, 1, color)
        win.blit(
            text,
            (
                self.x + (SQUARE_SIZE / 2 - text.get_width() / 2),
                self.y + (SQUARE_SIZE / 2 - text.get_height() / 2),
            ),
        ) 

    def draw_image(self, win, image: str):
        assert image in ["mine", "flag"], "unknown image"
        if image == "mine":
            img = mine_img
        elif image == "flag":
            img = flag_img

        rect = img.get_rect()
        rect = rect.move((self.x + int(0.1 * SQUARE_SIZE), self.y + int(0.1 * SQUARE_SIZE)))
        win.blit(img, rect)

    def draw_rect(self, win):
        if self.value == -2:
            pygame.draw.rect(win, "red", (self.x, self.y, SQUARE_SIZE, SQUARE_SIZE))
        elif self.value == 0:
            pygame.draw.rect(win, SELECTED_COLOR_EMPTY, (self.x, self.y, SQUARE_SIZE, SQUARE_SIZE))
        else:
            pygame.draw.rect(win, SELECTED_COLOR, (self.x, self.y, SQUARE_SIZE, SQUARE_SIZE))
        pygame.draw.rect(win, LINE_COLOR, (self.x, self.y, SQUARE_SIZE, SQUARE_SIZE), 1)     

    def draw(self, win):
        red = (255,0,0)
        green = (30,120,40)
        blue = (0,0,255)
        black = (0,0,0)
        if self.visible:
            self.draw_rect(win)

            if self.value == 1:
                self.draw_text(win, str(self.value), blue)
            elif self.value == 2:
                self.draw_text(win, str(self.value), green)
            elif self.value > 2:
                self.draw_text(win, str(self.value), red)
            elif self.value < 0:
                self.draw_image(win, "mine")
        elif self.flag:
            self.draw_rect(win)
            self.draw_image(win, "flag")
        else:
            pygame.draw.rect(win, LINE_COLOR, (self.x, self.y, SQUARE_SIZE, SQUARE_SIZE), 1)

    def get_surrounding_squares(self) -> list[str]:
        surrounding_squares = []
        row = self.row
        col = self.col

        for i in range(3):
            for j in range(3):
                new_row = row + i - 1
                new_col = col + j - 1
                pos = f"{new_row}_{new_col}"
                if 0 <= new_row < ROWS and 0 <= new_col < COLS:
                    if not pos == f"{row}_{col}":
                        surrounding_squares.append(pos)

        return surrounding_squares

    def add_value(self):
        if self.value != -1:
            self.value += 1
        
    def set_bomb(self):
        self.value = -1

    def set_flag(self):
        if not self.visible:
            if self.flag:
                self.flag = False
            else:
                self.flag = True

    def make_visible(self):
        if not self.visible:
            self.visible = True

class Game():
    def __init__(self, rows: int, cols: int, square_size: int):
        self.game_over = False
        self.game_won = False
        self.game_over_flag = False
        self.rows = rows
        self.cols = cols
        self.square_size = square_size
        self.total_squares = rows * cols
        self.visible_squares = 0
        self.flagged_squares = 0
        self.number_of_mines = NR_OF_MINES
        self.squares = self.create_level()

    def generate_bombs(self, squares) -> None:
        keys = squares.keys()

        mines = random.sample(sorted(keys),self.number_of_mines)

        for idx in mines:
            squares[idx].set_bomb()
            surr_squares = squares[idx].get_surrounding_squares()
            for ss in surr_squares:
                squares[ss].add_value()

    def create_level(self) -> dict:
        squares = {}

        for i in range(self.rows):
            for j in range(self.cols):
                row = i
                col = j
                squares[f"{row}_{col}"] = Square(row,col)

        self.generate_bombs(squares)
        return squares

    def update_square_count(self):
        visible_vals = [square.visible for _, square in self.squares.items()]
        flag_vals = [square.flag for _, square in self.squares.items()]
        self.visible_squares = sum(visible_vals)
        self.flagged_squares = sum(flag_vals)

    def check_win(self):
        self.update_square_count()
        if self.total_squares - self.visible_squares == self.number_of_mines:
            self.game_won = True
        return self.game_won
    
    def end_game(self):
        self.game_over = True
        for key, square in self.squares.items():
            if square.value < 0:
                square.make_visible()
                square.flag = False

    def reset_game(self):
        self.game_won = False
        self.game_over = False
        self.game_over_flag = False
        self.squares = self.create_level()
        self.visible_squares = 0
        self.flagged_squares = 0

    def select_square(self, pos):
        col = pos[0] // self.square_size
        row = pos[1] // self.square_size

        idx = f"{row}_{col}"
        if self.squares[idx].flag:
            self.squares[idx].set_flag()
        else:
            self.squares[idx].make_visible()
            if self.squares[idx].value < 0:
                self.squares[idx].value = -2
                self.end_game()
            elif self.squares[idx].value == 0:
                self.select_empty_field(self.squares[idx])

            if self.check_win():
                self.end_game()

    def flag_square(self, pos):
        col = pos[0] // self.square_size
        row = pos[1] // self.square_size

        idx = f"{row}_{col}"
        self.squares[idx].set_flag()
        self.update_square_count()


    def select_surrounding_empty_squares(self, square):
        squares_to_update = square.get_surrounding_squares() # check squares surrounding the selected square
        
        for idx in squares_to_update:
            surrounding_square = self.squares[idx]
            if not surrounding_square.visible and not surrounding_square.flag:
                surrounding_square.make_visible()

        return squares_to_update

    def select_empty_field(self, starting_square):
        squares_to_update = self.select_surrounding_empty_squares(starting_square)

        while squares_to_update:
            idx = squares_to_update[0]
            square = self.squares[idx]
            
            if square.value == 0:
                new_squares = square.get_surrounding_squares()
                for ns in new_squares:
                    new_square = self.squares[ns]
                    if new_square.value == 0 and not new_square.visible:
                        squares_to_update.append(ns)
                
                _ = self.select_surrounding_empty_squares(square)
                
            squares_to_update.remove(idx)

def draw(win, game):
    win.fill(BG_COLOR)

    draw_menu(win, game)

    for name, square in game.squares.items():
        square.draw(win)

    if game.game_over:
        if not game.game_over_flag:
            pygame.display.update()
            pygame.time.wait(1000)
            game.game_over_flag = True
        draw_game_over_window(win, game)

    pygame.display.update()

def draw_menu(win, game):
    pygame.draw.rect(win, LINE_COLOR, (0, ROWS * game.square_size, COLS * game.square_size, MENU_HEIGHT), 2)
    box_height = int(game.square_size * 1.5)
    box_width = game.square_size * 2
    box_x = game.square_size
    box_y = ROWS * game.square_size + int(0.75 * game.square_size)
    text_flags = GO_FONT.render(str(game.flagged_squares), 1, "red")
    text_mines = GO_FONT.render(str(game.number_of_mines), 1, "red")
    pygame.draw.rect(win, "black", (box_x, box_y, box_width, box_height))
    pygame.draw.rect(win, LINE_COLOR, (box_x, box_y, box_width, box_height), 2)
    win.blit(text_flags, (box_x + box_width // 2 - text_flags.get_width() // 2, box_y + box_height // 2 - text_flags.get_height() // 2))
    
    rect = flag_img_menu.get_rect()
    rect = rect.move((box_x + box_width + 5, box_y + box_height // 2 - flag_img_menu.get_height() // 2))
    win.blit(flag_img_menu, rect)

    box_x = (COLS - 3) * game.square_size
    pygame.draw.rect(win, "black", (box_x, box_y, box_width, box_height))
    pygame.draw.rect(win, LINE_COLOR, (box_x, box_y, box_width, box_height), 2)
    win.blit(text_mines, (box_x + box_width // 2 - text_mines.get_width() // 2, box_y + box_height // 2 - text_flags.get_height() // 2))

    rect = mine_img_menu.get_rect()
    rect = rect.move((box_x - 8 - mine_img_menu.get_width(), box_y + box_height // 2 - mine_img_menu.get_height() // 2))
    win.blit(mine_img_menu, rect)

def draw_game_over_window(win, game):
    if game.game_won:
        go_str = "YOU WIN!"
    else:
        go_str = "GAME OVER!"
        
    text_go = GO_FONT.render(go_str, 1, (95,95,95))
    text_rs = GO_FONT.render("Press [SPACE] to restart game", 1, (95,95,95))

    box_height = game.square_size * 4.5
    box_width = text_rs.get_width() + game.square_size * 2
    box_x = COLS * game.square_size // 2 - box_width // 2
    box_y = ROWS * game.square_size // 2  - box_height // 2
    pygame.draw.rect(win, (200, 200, 200), (box_x, box_y, box_width, box_height))
    pygame.draw.rect(win, (180, 180, 180), (box_x, box_y, box_width, box_height), 4)

    win.blit(
        text_go,
        (
            COLS * game.square_size // 2 - text_go.get_width() // 2,
            ROWS * game.square_size // 2 - text_go.get_height() // 2 - game.square_size,
        ),
    ) 

    win.blit(
        text_rs,
        (
            COLS * game.square_size // 2 - text_rs.get_width() // 2,
            ROWS * game.square_size // 2 - text_rs.get_height() // 2 + game.square_size,
        ),
    ) 


def main(win):
    run = True
    clock = pygame.time.Clock()

    game = Game(ROWS, COLS, SQUARE_SIZE)
    while run:
        clock.tick(60)
    
        for event in pygame.event.get():

            # Check for QUIT event      
            if event.type == pygame.QUIT:
                run = False
                break
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                pos = pygame.mouse.get_pos()
                if not game.game_over:
                    game.select_square(pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 3:
                pos = pygame.mouse.get_pos()
                if not game.game_over:
                    game.flag_square(pos)
            elif event.type == pygame.KEYUP and event.key == pygame.K_SPACE and game.game_over:
                game.reset_game()

        draw(win, game)

    pygame.quit()

if __name__ == "__main__":
    main(win)