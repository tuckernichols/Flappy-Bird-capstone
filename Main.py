import pygame
import sys
import os
import Bird
import Pipe


# UI settings
WIDTH = 1000
HEIGHT = 700

# Game settings
POLE_WIDTH = 300
GAP_BETWEEN_POLES = 150
NEXT_POLE_DISTANCE = 120
BIRD_SPAWN_Y = 150
PIPE_SPEED = 4
FPS = 60

# Evolution settings
STARTING_POPULATION = 100
MAX_SURVIVORS = 20

# imgs
backround_img = pygame.image.load(os.path.join("Images/flappy_bird_backround2.png"))
backround_img = pygame.transform.scale(backround_img, (WIDTH, HEIGHT))


def should_spawn_pipe(count):
    if count % NEXT_POLE_DISTANCE == 0 or count == 0:
        return True
    else:
        return False


def generate_pipes(pipes_array):
    for p in pipes_array:
        p.draw_pipe(SCREEN=SCREEN)
        if p.x < -120:
            pipes.remove(p)


def evolve(survivors):
    new_pop = []
    for s in survivors:
        new_pop.append(s.clone())
        s.reproduce(new_pop, 4, 0.1, 0.3)
    return new_pop


# Initialize Pygame
pygame.init()
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird")

# pygame init
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)
running = True
frame_count = 0

# pipes init
pipes = [Pipe.Pipe()]

# evolution init
generation = 1
bird_agents = [Bird.BirdAgent() for _ in range(STARTING_POPULATION)]
dead_agents = []


while running:
    frame_count += 1

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if bird_agents:
                Bird.BirdAgent.print_network(bird_agents[0], generation)            # print weights and bias

    if frame_count % 700 == 0 and GAP_BETWEEN_POLES >= 50:
        print("!! Pole gap shrinking !!")
        GAP_BETWEEN_POLES = int(GAP_BETWEEN_POLES * 0.8)   # - 20% until size is in 1/3 original

    # --- Background and pipes ---
    SCREEN.blit(backround_img, (0, 0))

    if should_spawn_pipe(frame_count):
        pipes.append(Pipe.Pipe())
    generate_pipes(pipes)

    # --- AI birds ---
    alive = []
    for agent in bird_agents:
        agent.score += 1
        agent.draw_bird(SCREEN=SCREEN)

        nextPipe = Pipe.get_next_pipe(pipe_list=pipes)
        if nextPipe is None:
            alive.append(agent)
            continue

        if agent.top_bottom_collision() or nextPipe.collides_with_pipe(150, agent.y):
            dead_agents.append(agent)
            continue

        inputs = [
            (agent.y - nextPipe.get_top()) / 300,       # bird relative to top of gap
            (agent.y - nextPipe.get_bottom()) / 300,    # bird relative to bottom of gap
            agent.get_velo() / 15,                      # vertical speed
            (nextPipe.get_x() - 150) / 500,             # horizontal distance to pipe
        ]
        if agent.flap_decision(inputs) > 0:
            agent.flap()
        alive.append(agent)

    bird_agents = alive

    # New generation when 20 or fewer remain
    if len(bird_agents) <= MAX_SURVIVORS:
        pool = sorted(bird_agents + dead_agents, key=lambda a: a.score, reverse=True)[:20]
        print(f"Generation {generation} best score: {pool[0].score}")
        bird_agents = evolve(pool)
        dead_agents = []
        generation += 1
        pipes = [Pipe.Pipe()]       # reset game
        frame_count = 0

    hud = font.render(f"Gen {generation}   Alive {len(bird_agents)}", True, (255, 255, 255))
    SCREEN.blit(hud, (10, 10))

    pygame.display.flip()
    clock.tick(FPS)

    pygame.display.flip()
    # Limit FPS
    clock.tick(FPS)

# Quit
print(" \n \n  GAME OVER RESET \n \n \n")
pygame.quit()
sys.exit()