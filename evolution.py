import random;
from network import Neural_Network

def normalize_fitness(dead_dinos):
    sum = 0
    for dino in dead_dinos:
        sum += dino.fitness
    for dino in dead_dinos:
        dino.fitness = dino.fitness / sum

def select_parent(dead_dinos):
    random_num = random.random()
    curr_sum = 0
    for dino in dead_dinos:
        curr_sum += dino.fitness
        if random_num <= curr_sum:
            return dino
    return dead_dinos[-1] # base case

def next_gen(dead_dinos, num_dinos):
    next_gen = []
    best_dino = dead_dinos[0] #fiteness is intialized as 0
    normalize_fitness(dead_dinos)
    for dino in dead_dinos:
        if dino.fitness > best_dino.fitness:
            best_dino = dino
    best_brain = best_dino.brain.copy()
    next_gen.append(best_brain)

    for i in range(num_dinos-1):
        curr_dino = select_parent(dead_dinos)
        next_gen_dino = curr_dino.brain.copy() #size of 50, 360, copy network brain
        next_gen_dino.mutate()
        next_gen.append(next_gen_dino)
    return next_gen
