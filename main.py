import pygame, sys, random
import numpy as np
import pickle
from network import Neural_Network
from evolution import next_gen
pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock();
pygame.display.set_caption("dino game")

game_font = pygame.font.Font(None, 24)
# global vars
running_sprites = [pygame.transform.scale(pygame.image.load("assets/Dino1.png"), (80, 100)), 
                           pygame.transform.scale(pygame.image.load("assets/Dino2.png"), (80, 100))]
ducking_sprites = [pygame.transform.scale(pygame.image.load("assets/DinoDucking1.png"), (110,60)),
                           pygame.transform.scale(pygame.image.load("assets/DinoDucking2.png"), (110,60))]
generation = 0

#clases
class Dino(pygame.sprite.Sprite):
    def __init__(self, x_pos, y_pos, brain):
        super().__init__()

        self.dead = False
        self.score = 0
        self.fitness = 0
        if not brain:
            self.brain = Neural_Network(4, 4, 5) # 4 inoputs: next object x, next object y, dino y, game speed
        else:
            self.brain = brain.copy()
        # self.running_sprites = []

        # self.running_sprites.append()
        # self.running_sprites.append()

        
        self.x = x_pos
        self.pos_y = float(y_pos)
        self.vel_y = 0
        self.jump_strength = -17


        self.current_image = 0
        self.image = running_sprites[self.current_image]
        self.rect = self.image.get_rect(center=(self.x,round(self.pos_y)))

        self.velocity = 50
        self.gravity = 0.6
        self.ducking = False

        self.ducking_sprites = []
        # self.ducking_sprites.append()
        # self.ducking_sprites.append(pygame.transform.scale(pygame.image.load("assets/DinoDucking2.png"), (110,60)))

    
    def animate(self):
        self.current_image+=0.05
        if self.current_image >= 2:
            self.current_image = 0
        self.apply_gravity()

        if self.ducking:
            self.image = ducking_sprites[int(self.current_image)]
        else: 
            self.image = running_sprites[int(self.current_image)]
        self.rect = self.image.get_rect(center=(self.x, round(self.pos_y)))
    def update(self):
        self.animate()
        
    def duck(self):
        if self.rect.centery >= 360:
            self.ducking = True
            self.pos_y = 380.0
            self.rect = self.image.get_rect(center=(self.x, round(self.pos_y)))
    def unduck(self):
        if self.ducking: 
            self.ducking = False
            self.pos_y = 360.0
            self.rect = self.image.get_rect(center=(self.x, round(self.pos_y)))
    def apply_gravity(self):
        self.vel_y += self.gravity
        self.pos_y += self.vel_y

        # Clamp to ground
        if self.ducking:
            ground_y = 380.0 
        else:
            ground_y = 360.0
        if self.pos_y >= ground_y:
            self.pos_y = ground_y
            self.vel_y = 0.0
        self.rect.centery = round(self.pos_y)
    def jump(self):
        if self.rect.centery >= 360:
            self.ducking = False
            self.score = max(0, self.score - 0.05)
            self.vel_y = self.jump_strength
    def calculate_fitness(self):
        self.fitness = self.score**2
class Cactus(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.x = x
        self.y = y

        self.distance_between = 40
        self.cacti = []
        for i in range(1,7):
            self.cacti.append(pygame.transform.scale(pygame.image.load(f"assets/cactus/cactus{i}.png"), (100,100)))
        
        self.image = random.choice(self.cacti)
        self.rect = self.image.get_rect(center=(self.x,self.y))

    def update(self):
        self.x -= game_speed
        self.rect = self.image.get_rect(center=(self.x, self.y))
        if self.rect.right < 0:
            self.kill()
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
        if self.rect.right < 0:
            self.kill()

# Variables
game_speed = 5
game_over = False
#player_score = 0
max_score = 0
game_over_time = 0
spawn_obstacle = False
obstacle_tick = 0
#restart_game = False

# surface
ground = pygame.image.load("assets/ground.png")
# span ground to entire screen of 1280 by 80
ground = pygame.transform.scale(ground, (1280, 20))
ground_x = 0
ground_rect = ground.get_rect(center=(640, 400))

dino_group = pygame.sprite.Group()
dead_dinos = []
#objects
#dinosaur = Dino(50, 360)
#dino_group.add(dinosaur)
for i in range(150):
    dinosaur = Dino(50, 360, None)
    dino_group.add(dinosaur)


obstacle_group = pygame.sprite.Group()

# functions
def end_game():
    global max_score
    highest_score = 0
    index = 0
    for i in range(len(dead_dinos)):
        if dead_dinos[i].score > highest_score:
            highest_score = dead_dinos[i].score 
            index = i
        dead_dinos[i].calculate_fitness()
    
    score_text = game_font.render(f"Highest score: {int(dead_dinos[index].score)}", True, "black")
    score_rect = score_text.get_rect(center=(640, 340))
    if highest_score > max_score:
        max_score = dead_dinos[index].score
        with open("best_dino.pkl", "wb") as f:
            pickle.dump({
                "brain": dead_dinos[index].brain,
                "score": max_score,
                "generation": generation,
            }, f)
        print(f"Exported new best. Gen {generation} | Score: {max_score:.2f}")
    generation_text = game_font.render(f"Generation: {generation}", True, "black")
    generation_rect = score_text.get_rect(center=(640, 320))
    screen.blit(score_text, score_rect)
    screen.blit(generation_text, generation_rect)
    
def reset():
    global generation, game_speed, dino_group
    game_speed = 5
    obstacle_group.empty()
    dino_group.empty()
    # for i in range(50):
    #     dinosaur = Dino(50, 360)
    #     dino_group.add(dinosaur)
    next_brains = next_gen(dead_dinos, 150)
    for brain in next_brains:
        dino_group.add(Dino(50, 360, brain))
    for i in range(3):
        dino_group.add(Dino(50, 360, None)) #add 3 new variations in case not enough variation in pool
    dead_dinos.clear()
    generation += 1
    #restart_game = True

def next_obstacle():
    global obstacle_group, game_speed
    max_dist = 5000 #arbitrary large number past our possible x dist
    closest_obst = None
    for obstacle in obstacle_group:
        if obstacle.x > 0:
            if obstacle.x < max_dist:
                max_dist = obstacle.x
                closest_obst = obstacle
    if closest_obst is not None:
        return [closest_obst.x/1280, closest_obst.y/720, game_speed/20] # return nromalized positioning + game speed (20 for now)
    return [1, 1, game_speed/20] #no obstacles


while True: 
    keys = pygame.key.get_pressed()
    
    temp_trace = 0
    
    # for dino in dino_group:
    #     if temp_trace%4 == 0:
    #         dino.duck()
    #     elif temp_trace%4 == 1:
    #         dino.unduck()
    #     elif temp_trace%4 == 2:
    #         dino.jump()
    #     temp_trace+=1
        
    # if keys[pygame.K_DOWN]:
    #     dinosaur.duck()
    # else:
    #     if dinosaur.ducking:
    #         dinosaur.unduck();

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        # in the future when I add the actual training, make sure it isnt key_down and instead just a delay and a bool or something
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                reset()
                game_over = False
    #     if event.type == pygame.KEYDOWN:
    #         if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
    #             dinosaur.jump()

    screen.fill("white")
    for dino in dino_group:
        if pygame.sprite.spritecollide(dino, obstacle_group, False):
            dead_dinos.append(dino)
    for dead in dead_dinos:
        dead.kill()
    
    if not dino_group and not game_over:
        game_over = True
        game_over_time = pygame.time.get_ticks()
    # if pygame.sprite.spritecollide(dino_group.sprite, obstacle_group, False):
    #     game_over = True
    if game_over:
        end_game()
        if generation <= 400 and max_score < 200 and pygame.time.get_ticks() - game_over_time >= 2000:
            reset()
            game_over = False

        

    if not game_over:
        game_speed += 0.0025
        world_inputs = next_obstacle()
        for dino in dino_group:
            dino.score += 0.01
            # make a move
            inputs = world_inputs + [dino.pos_y / 720] #add in dino y pos as input
            move = dino.brain.predict(inputs)
            index_max = int(np.argmax(move))
            if index_max == 0:
                dino.jump()
            elif index_max == 1:
                dino.duck()
            elif index_max == 2:
                dino.unduck()
        
        #player_score += 0.01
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
    
    