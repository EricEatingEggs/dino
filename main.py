import pygame, sys, random

pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock();
pygame.display.set_caption("dino game")

game_font = pygame.font.Font(None, 24)

#clases
class Dino(pygame.sprite.Sprite):
    def __init__(self, x_pos, y_pos):
        super().__init__()

        self.running_sprites = []

        self.running_sprites.append(pygame.transform.scale(pygame.image.load("assets/Dino1.png"), (80, 100)))
        self.running_sprites.append(pygame.transform.scale(pygame.image.load("assets/Dino2.png"), (80, 100)))

        
        self.x = x_pos
        self.y = y_pos

        self.current_image = 0
        self.image = self.running_sprites[self.current_image]
        self.rect = self.image.get_rect(center=(self.x,self.y))

        self.velocity = 50
        self.gravity = 4.5
        self.ducking = False

        self.ducking_sprites = []
        self.ducking_sprites.append(pygame.transform.scale(pygame.image.load("assets/DinoDucking1.png"), (110,60)))
        self.ducking_sprites.append(pygame.transform.scale(pygame.image.load("assets/DinoDucking2.png"), (110,60)))

    
    def animate(self):
        self.current_image+=0.05
        if self.current_image >= 2:
            self.current_image = 0
        self.apply_gravity()

        if self.ducking:
            self.image = self.ducking_sprites[int(self.current_image)]
        else: 
            self.image = self.running_sprites[int(self.current_image)]
    def update(self):
        self.animate()
        
    def duck(self):
        self.ducking = True
        self.rect.centery = 380
    def unduck(self):
        self.ducking = False
        self.rect.centery = 360
    def apply_gravity(self):
        if self.rect.centery <= 360:
            self.rect.centery += self.gravity
    def jump(self):
        if self.rect.centery >= 360:
            while self.rect.centery > 40:
                 self.rect.centery -= 1
                # rect.center = (round(pos_x), round(self.rect.centery - 0.05))
class Cactus(pygame.sprite.Sprite):
    def __init__(self, x_pos, y_pos):
        super().__init__()
        self.x_pos = x_pos
        self.y_pos = y_pos

        self.distance_between = 40
        self.cacti = []
        for i in range(1,7):
            self.cacti.append(pygame.transform.scale(pygame.image.load(f"assets/cactus/cactus{i}.png"), (100,100)))
        
        self.image = random.choice(self.cacti)
        self.rect = self.image.get_rect(center=(self.x_pos,self.y_pos))

    def update(self):
        self.x_pos -= game_speed
        self.rect = self.image.get_rect(center=(self.x_pos, self.y_pos))
class Pterosaur(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.x = x
        self.y = y

        self.pteros_sprites = []
        self.pteros_sprites.append(pygame.transform.scale(pygame.image.load("assets/Ptero1.png"), (70, 60)))
        self.pteros_sprites.append(pygame.transform.scale(pygame.image.load("assets/Ptero2.png"), (70, 60)))

        self.current_image = 0;
        self.image = self.pteros_sprites[self.current_image]
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def update(self):
        self.x -= (game_speed + 0.5)
        self.current_image += 0.05
        if self.current_image >= 2:
            self.current_image = 0
        self.image = self.pteros_sprites[int (self.current_image)]
        self.rect = self.image.get_rect(center=(self.x, self.y))

# Variables
game_speed = 5
game_over = False
player_score = 0
spawn_obstacle = False
obstacle_tick = 0

# surface
ground = pygame.image.load("assets/ground.png")
# span ground to entire screen of 1280 by 80
ground = pygame.transform.scale(ground, (1280, 20))
ground_x = 0
ground_rect = ground.get_rect(center=(640, 400))

dino_group = pygame.sprite.GroupSingle()
#objects
dinosaur = Dino(50, 360)
dino_group.add(dinosaur)

obstacle_group = pygame.sprite.Group()

# functions
def end_game():
    global player_score, game_speed
    score_text = game_font.render(f"Score: {int(player_score)}", True, "black")
    score_rect = score_text.get_rect(center=(640, 340))
    screen.blit(score_text, score_rect)
    game_speed = 5
    obstacle_group.empty()

while True: 
    keys = pygame.key.get_pressed()
    
    if keys[pygame.K_DOWN]:
        dinosaur.duck()
    else:
        if dinosaur.ducking:
            dinosaur.unduck();

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                dinosaur.jump()

    screen.fill("white")
    
    if pygame.sprite.spritecollide(dino_group.sprite, obstacle_group, False):
        game_over = True
    if game_over:
        end_game()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                game_over = False

    if not game_over:
        game_speed += 0.0025
        player_score += 0.01
        if pygame.time.get_ticks() - obstacle_tick > 1000:
            spawn_obstacle = True
        if spawn_obstacle:
            randomizer = random.choice(range(1,50))
            if randomizer < 7:
                cactus = Cactus(1240, 340)
                obstacle_group.add(cactus)
                obstacle_tick = pygame.time.get_ticks()
                spawn_obstacle = False
            elif randomizer < 10:
                pick_height =  random.choice(range(1,3))
                if pick_height == 1:
                    ptero_height = 250
                elif pick_height == 2: 
                    ptero_height = 300
                else:
                    ptero_height = 270
                #random.choice(range(250, 310))
                ptero = Pterosaur(1200, ptero_height)
                obstacle_group.add(ptero)
                obstacle_tick = pygame.time.get_ticks()
                spawn_obstacle = False
    dino_group.update();
    dino_group.draw(screen)
    
    obstacle_group.update();
    obstacle_group.draw(screen)

    
    ground_x -= (1+(game_speed/2))

    screen.blit(ground, (ground_x, 360))
    screen.blit(ground, (ground_x+1280, 360))
    if ground_x <= -1280:
        ground_x = 0
    clock.tick(120)
    pygame.display.update()
    