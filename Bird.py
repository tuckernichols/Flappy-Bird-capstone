import pygame.image
import os
import random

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

    def collision(self):
        if self.y > 640 or self.y < -10:        # top / bottom collision
            return True
        else:
            pass

    def get_height(self):
        return self.y

    def get_velo(self):
        return self.velocity_y


class BirdAgent(Bird):                     # class Bird_agent inherits from bird
    HIDDEN_LAYER_SIZE = 6

    def __init__(self):
        super().__init__()
        self.network = self.init_network(self.HIDDEN_LAYER_SIZE)

    def init_network(self, hidden_size):
        rnd = random.Random()

        return {
            "weights_1": [[rnd.uniform(-1, 1) for _ in range(hidden_size)] for _ in range(4)],
            # create an array 6x4 of all weights in layer  1
            "bias_1": [rnd.uniform(-1, 1) for _ in range(hidden_size)],
            "weights_2": [[rnd.uniform(-1, 1) for _ in range(hidden_size)]],
            "bias_2": rnd.uniform(-1, 1)
        }

    #   4 x 6+b1 x 1+b2

    def flap_decision(self, inputs):
        hidden = self.network["bias_1"].copy()
        print(hidden)
        for h_idx in range(len(hidden)):
            for input in inputs:
                for weight in self.network["weights_1"]:
                    hidden[h_idx] += input * weight



    def decision_visuallization(self, top_pipe_VTD, bottom_pipe_VTD, pipe_HD):
        top_pipe_VTD = self.y - top_pipe_VTD
        bottom_pipe_VTD = self.y - bottom_pipe_VTD
        pipe_HD -= self.BIRD_SPAWN_Y - 70
        inputs = [top_pipe_VTD, bottom_pipe_VTD, pipe_HD, self.velocity_y]
        print(inputs[2])
        # print("topVTD,        bottomVTD,       HD,  B.velo")

    # Vertical distance from bird to top of next pipe gap.
    # Vertical distance from bird to bottom of next pipe gap.
    # Horizontal distance to next pipe.
    # Bird’s current vertical velocity.


tester = BirdAgent()
for line in tester.network["weights_1"]:
    print(line)