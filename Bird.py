import pygame.image
import os
import random
import math
import copy

bird_img = pygame.image.load(os.path.join("Images/ChatGPT Image Sep 16, 2026, 06_55_27 PM.png"))
bird_img = pygame.transform.scale(bird_img, (70, 55))

class Bird():
    GRAVITY = -2.3
    FLAP_STRENGTH = 12
    MAX_SPEED = -15
    BIRD_SPAWN_Y = 150

    def __init__(self):
        self.y = 300
        self.velocity_y = 0

    def draw_bird(self, SCREEN):
        if self.velocity_y > self.MAX_SPEED:        # inceasing gravity
            self.velocity_y += self.GRAVITY
        self.y -= self.velocity_y           # in the frame
        SCREEN.blit(bird_img, (150, self.y))

    def flap(self):
        self.velocity_y = self.FLAP_STRENGTH + self.velocity_y / 5

    def top_bottom_collision(self):
        if self.y > 640 or self.y < -10:        # top / bottom collision
            return True


    def get_height(self):
        return self.y

    def get_velo(self):
        return self.velocity_y


class BirdAgent(Bird):                     # class Bird_agent inherits from bird
    HIDDEN_LAYER_SIZE = 6
    score = 0

    def __init__(self, network=None):
        super().__init__()
        self.network = network if network is not None else self.init_network(self.HIDDEN_LAYER_SIZE)

    def clone(self):
        return BirdAgent(copy.deepcopy(self.network))

    def init_network(self, hidden_size):
        rnd = random.Random()

        return {
            "weights_1": [[rnd.uniform(-1, 1) for _ in range(hidden_size)] for _ in range(4)],
            # create an array 6x4 of all weights in layer  1
            "bias_1": [rnd.uniform(-1, 1) for _ in range(hidden_size)],
            "weights_2": [rnd.uniform(-1, 1) for _ in range(hidden_size)],
            "bias_2": rnd.uniform(-1, 1)
        }

    #   4 x 6+b1 x 1+b2

    def flap_decision(self, inputs):
        hidden = []
        bias_1 = self.network["bias_1"].copy()
        for j in range(len(bias_1)):
            total = bias_1[j]
            for i in range(len(inputs)):
                total += inputs[i] * self.network["weights_1"][i][j]
            hidden.append(math.tanh(total))

        total = 0
        for j in range(len(hidden)):
            total += hidden[j] * self.network["weights_2"][j]

        total += self.network["bias_2"]
        output = math.tanh(total)

        return output

    def mutate(self, rate=0.1, strength=0.3):
        def m(w):
            return w + random.gauss(0, strength) if random.random() < rate else w

        return BirdAgent({
            "weights_1": [[m(w) for w in row] for row in self.network["weights_1"]],
            "bias_1": [m(b) for b in self.network["bias_1"]],
            "weights_2": [m(w) for w in self.network["weights_2"]],
            "bias_2": m(self.network["bias_2"]),
        })

    def reproduce(self, bird_list, num_mutants=4, rate=0.1, strength=0.3):
        for _ in range(num_mutants):
            new = self.mutate(rate, strength)
            bird_list.append(new)

    INPUT_NAMES = ["vs top", "vs bottom", "velocity", "pipe dist"]

    def print_network(agent, generation):            # chat added this
        net = agent.network
        n = len(net["bias_1"])

        print("\n" + "=" * 72)
        print(f"FIRST BIRD | generation {generation} | score {agent.score}")
        print("=" * 72)

        # Layer 1: each row is an input, each column is a hidden neuron
        print("\nLAYER 1 WEIGHTS (input -> hidden)")
        print(f"{'':<12}" + "".join(f"{'H' + str(j + 1):>9}" for j in range(n)))
        for i, row in enumerate(net["weights_1"]):
            print(f"{agent.INPUT_NAMES[i]:<12}" + "".join(f"{w:>+9.2f}" for w in row))
        print(f"{'bias':<12}" + "".join(f"{b:>+9.2f}" for b in net["bias_1"]))

        # Layer 2: one weight per hidden neuron into the single output
        print("\nLAYER 2 WEIGHTS (hidden -> output)")
        print(f"{'':<12}" + "".join(f"{'H' + str(j + 1):>9}" for j in range(n)))
        print(f"{'weight':<12}" + "".join(f"{w:>+9.2f}" for w in net["weights_2"]))
        print(f"{'output bias':<12}{net['bias_2']:>+9.2f}")
        print("=" * 72 + "\n")
