
#introducing collision between balls
import math

#random function for the random velocity vectors of balls
import random 

#initialize pygame
import pygame
pygame.init()

#window size
Height = 600
Width = 800
screen = pygame.display.set_mode((Width, Height))
pygame.display.set_caption("This is my first window")

#fps
fps = 60
timer = pygame.time.Clock()

#game variables
wall_thickness = 10
gravity = 0.5
bounce_stop = 1

#track pos of mouse to get moment vector
mouse_trajectory = []


class Ball:
    def __init__(self, x_pos, y_pos, radius, color, mass, retention, x_speed, y_speed, id, friction):
        self.x_pos = x_pos
        self.y_pos = y_pos
        self.radius = radius
        self.mass = mass
        self.retention = retention
        self.x_speed = x_speed
        self.y_speed = y_speed
        self.color = color
        self.id = id
        self.selected = False
        self.circle = None
        self.friction = friction
        
    def draw(self):
        self.circle = pygame.draw.circle(screen, self.color, (int(self.x_pos), int(self.y_pos)), self.radius)
        
    def gravity(self):
        if not self.selected:

            #bottom wall
            floor = Height - (self.radius + wall_thickness / 2)

            if self.y_pos < floor or self.y_speed < 0:
                self.y_speed += gravity
            else:
                self.y_speed = 0

            #for stopping motion
            if self.y_pos >= floor - 1 and self.y_speed == 0:
                if self.x_speed > 0:
                    self.x_speed = max(0, self.x_speed - self.friction)
                elif self.x_speed < 0:
                    self.x_speed = min(0, self.x_speed + self.friction)

        else:
            self.x_speed = x_push
            self.y_speed = y_push
            

        return self.x_speed, self.y_speed
    
    def update_position(self, mouse):
        if not self.selected:
            self.x_pos += self.x_speed
            self.y_pos += self.y_speed
        else:
            self.x_pos = mouse[0]
            self.y_pos = mouse[1]

    #wall collision detection and response
    def wall_collision(self):
        if self.selected:
            return

        #wall boundaries
        left_limit = self.radius + wall_thickness / 2
        right_limit = Width - self.radius - wall_thickness / 2
        ceiling = self.radius + wall_thickness / 2
        floor = Height - self.radius - wall_thickness / 2

        #left wall
        if self.x_pos <= left_limit:
            self.x_pos = left_limit

            if self.x_speed < 0:
                self.x_speed *= -self.retention

        #right wall
        elif self.x_pos >= right_limit:
            self.x_pos = right_limit

            if self.x_speed > 0:
                self.x_speed *= -self.retention

        #top wall
        if self.y_pos <= ceiling:
            self.y_pos = ceiling

            if self.y_speed < 0:
                self.y_speed *= -self.retention

        #bottom wall
        elif self.y_pos >= floor:
            self.y_pos = floor

            if self.y_speed > bounce_stop:
                self.y_speed *= -self.retention
            elif self.y_speed > 0:
                self.y_speed = 0

        #stop very small bouncing velocities
        if abs(self.x_speed) < bounce_stop:
            self.x_speed = 0

        if abs(self.y_speed) < bounce_stop and self.y_pos >= floor:
            self.y_speed = 0

    def check_select(self, pos):
        self.selected = False

        if self.circle and self.circle.collidepoint(pos):
            self.selected = True

        return self.selected


def draw_walls(): 
    left = pygame.draw.line(screen, 'white', (0, 0), (0, Height), wall_thickness)
    right = pygame.draw.line(screen, 'white', (Width - 1, 0), (Width - 1, Height - 1), wall_thickness)
    top = pygame.draw.line(screen, 'white', (0, 0), (Width, 0), wall_thickness)
    bottom = pygame.draw.line(screen, 'white', (0, Height - 1), (Width - 1, Height - 1), wall_thickness)
    
    wall_list = [left, top, right, bottom]
    return wall_list


#ball collision detection and response
def check_collision(ball1, ball2):
    
    if ball1.selected or ball2.selected:
        return
    
    #calculate distance between centre of balls
    dx = ball2.x_pos - ball1.x_pos
    dy = ball2.y_pos - ball1.y_pos
    distance = math.sqrt(dx**2 + dy**2)
    
    if distance < ball1.radius + ball2.radius:

        #avoid division by zero
        if distance == 0:
            dx = 1
            dy = 0
            distance = 1
        
        #calculating normal
        nx = dx / distance
        ny = dy / distance
        
        #overlap between balls
        overlap = ball1.radius + ball2.radius - distance
        
        #correction calculation
        inv_mass1 = 1 / ball1.mass
        inv_mass2 = 1 / ball2.mass

        correction = overlap / (inv_mass1 + inv_mass2)

        #separate overlapping balls
        ball1.x_pos -= correction * inv_mass1 * nx
        ball1.y_pos -= correction * inv_mass1 * ny
        
        ball2.x_pos += correction * inv_mass2 * nx
        ball2.y_pos += correction * inv_mass2 * ny
        
        #relative velocity
        x_relative_speed = ball2.x_speed - ball1.x_speed
        y_relative_speed = ball2.y_speed - ball1.y_speed
        
        #relative velocity along normal
        velocity_along_normal = x_relative_speed * nx + y_relative_speed * ny
        
        #only resolve collision if balls are moving towards each other
        if velocity_along_normal < 0:

            coeff_of_restitution = min(ball1.retention, ball2.retention)
            
            #calculating impulse factor
            impulse = -(1 + coeff_of_restitution) * velocity_along_normal
            impulse /= inv_mass1 + inv_mass2
            
            #applying impulse to balls
            ball1.x_speed -= (impulse * inv_mass1) * nx
            ball1.y_speed -= (impulse * inv_mass1) * ny
            
            ball2.x_speed += (impulse * inv_mass2) * nx
            ball2.y_speed += (impulse * inv_mass2) * ny


def calc_motion_vec():
    x_speed = 0
    y_speed = 0

    if len(mouse_trajectory) >= 15:
        x_speed = (mouse_trajectory[-1][0] - mouse_trajectory[0][0]) / len(mouse_trajectory)
        y_speed = (mouse_trajectory[-1][1] - mouse_trajectory[0][1]) / len(mouse_trajectory)

    return x_speed, y_speed


#Ball(self, x_pos, y_pos, radius, color, mass, retention, x_speed, y_speed, id, friction)
ball1 = Ball(random.randint(40, Width - 40), random.randint(40, Height - 40), 20, 'red', 500, 0.9, random.randint(0, 10), random.randint(0, 10), 1, random.uniform(0.0, 0.1))
ball2 = Ball(random.randint(60, Width - 60), random.randint(60, Height - 60), 30, 'blue', 100, 0.8, random.randint(0, 10), random.randint(0, 10), 2, random.uniform(0.0, 0.1))
ball3 = Ball(random.randint(80, Width - 80), random.randint(80, Height - 80), 40, 'green', 50, 0.8, random.randint(0, 10), random.randint(0, 10), 3, random.uniform(0.0, 0.1))
ball4 = Ball(random.randint(100, Width - 100), random.randint(100, Height - 100), 50, 'yellow', 200, 0.7, random.randint(0, 10), random.randint(0, 10), 4, random.uniform(0.0, 0.1))
ball5 = Ball(random.randint(120, Width - 120), random.randint(120, Height - 120), 60, 'purple', 100, 0.6, random.randint(0, 10), random.randint(0, 10), 5, random.uniform(0.0, 0.1))

balls_list = [ball1, ball2, ball3, ball4, ball5]


#main loop
run = True
while run:
    timer.tick(fps)
    screen.fill('Black')

    mouse_coordinates = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_trajectory.clear()

                for ball in reversed(balls_list):
                    if ball.check_select(event.pos):
                        break
        
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:

                x_push, y_push = calc_motion_vec()

                for ball in balls_list:
                    if ball.selected:
                        ball.x_speed = x_push
                        ball.y_speed = y_push

                    ball.selected = False

                mouse_trajectory.clear()

    # Record mouse movement only while dragging a ball
    if any(ball.selected for ball in balls_list):
        mouse_trajectory.append(mouse_coordinates)

        if len(mouse_trajectory) > 30:
            mouse_trajectory.pop(0)

    x_push, y_push = calc_motion_vec()
    
    #draw walls
    walls = draw_walls()
    
    #check movement
    for ball in balls_list:
        ball.x_speed, ball.y_speed = ball.gravity()

    #move balls
    for ball in balls_list:
        ball.update_position(mouse_coordinates)

    #check collision between balls
    #multiple iterations help resolve simultaneous overlaps
    for iteration in range(3):
        for i in range(len(balls_list)):
            for j in range(i + 1, len(balls_list)):
                check_collision(balls_list[i], balls_list[j])

        #recheck wall boundaries after ball collisions
        for ball in balls_list:
            ball.wall_collision()

    #draw balls
    for ball in balls_list:
        ball.draw()
    
    pygame.display.flip()
    
pygame.quit()
