import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
BLOCK_SIZE = 32
GRAVITY = 0.5
JUMP_STRENGTH = 10
PLAYER_SPEED = 5

# Colors
SKY_BLUE = (135, 206, 235)
GRASS_GREEN = (34, 139, 34)
DIRT_BROWN = (139, 69, 19)
STONE_GRAY = (128, 128, 128)
COAL_BLACK = (45, 45, 45)
PLAYER_SKIN = (255, 204, 153)
PLAYER_SHIRT = (0, 102, 204)
PLAYER_PANTS = (102, 51, 0)

# Create the screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Minecraft-like Pixel Game")
clock = pygame.time.Clock()

# Block types
AIR = 0
GRASS = 1
DIRT = 2
STONE = 3
COAL = 4

# Create the world
world_width = SCREEN_WIDTH // BLOCK_SIZE
world_height = SCREEN_HEIGHT // BLOCK_SIZE
world = [[AIR for _ in range(world_height)] for _ in range(world_width)]

# Generate terrain
for x in range(world_width):
    # Generate ground height
    ground_height = world_height - 5 - random.randint(0, 3)
    
    # Place grass at the top
    world[x][ground_height] = GRASS
    
    # Place dirt underneath
    for y in range(ground_height + 1, ground_height + 4):
        if y < world_height:
            world[x][y] = DIRT
    
    # Place stone deeper down
    for y in range(ground_height + 4, world_height):
        if y < world_height:
            world[x][y] = STONE
            
            # Randomly place coal ore
            if random.random() < 0.1:
                world[x][y] = COAL

# Player class
class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = BLOCK_SIZE - 4
        self.height = BLOCK_SIZE * 2 - 4
        self.vel_y = 0
        self.jumping = False
        self.inventory = {GRASS: 0, DIRT: 0, STONE: 0, COAL: 0}
        self.selected_block = GRASS
    
    def move(self, dx, dy):
        if not self.collision(self.x + dx, self.y):
            self.x += dx
        if not self.collision(self.x, self.y + dy):
            self.y += dy
        else:
            if dy > 0:  # If moving down (falling)
                self.vel_y = 0
                self.jumping = False
    
    def collision(self, x, y):
        # Check collision with blocks
        player_rect = pygame.Rect(x, y, self.width, self.height)
        for block_x in range(max(0, int(x // BLOCK_SIZE) - 1), min(world_width, int((x + self.width) // BLOCK_SIZE) + 1)):
            for block_y in range(max(0, int(y // BLOCK_SIZE) - 1), min(world_height, int((y + self.height) // BLOCK_SIZE) + 1)):
                if world[block_x][block_y] != AIR:
                    block_rect = pygame.Rect(block_x * BLOCK_SIZE, block_y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE)
                    if player_rect.colliderect(block_rect):
                        return True
        return False
    
    def update(self):
        # Apply gravity
        self.vel_y += GRAVITY
        self.move(0, self.vel_y)
        
        # Keep player within world bounds
        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        self.y = max(0, min(self.y, SCREEN_HEIGHT - self.height))
    
    def jump(self):
        if not self.jumping:
            self.vel_y = -JUMP_STRENGTH
            self.jumping = True
    
    def draw(self):
        # Draw player (simplified Minecraft-style character)
        # Head
        pygame.draw.rect(screen, PLAYER_SKIN, (self.x, self.y, self.width, BLOCK_SIZE))
        # Body (shirt)
        pygame.draw.rect(screen, PLAYER_SHIRT, (self.x, self.y + BLOCK_SIZE, self.width, BLOCK_SIZE // 2))
        # Pants
        pygame.draw.rect(screen, PLAYER_PANTS, (self.x, self.y + BLOCK_SIZE + BLOCK_SIZE // 2, self.width, BLOCK_SIZE // 2))
        
        # Draw eyes
        pygame.draw.rect(screen, (0, 0, 0), (self.x + 5, self.y + 8, 4, 4))
        pygame.draw.rect(screen, (0, 0, 0), (self.x + self.width - 9, self.y + 8, 4, 4))
        
        # Draw arms and legs (simplified)
        pygame.draw.rect(screen, PLAYER_SKIN, (self.x - 4, self.y + BLOCK_SIZE, 4, BLOCK_SIZE))
        pygame.draw.rect(screen, PLAYER_SKIN, (self.x + self.width, self.y + BLOCK_SIZE, 4, BLOCK_SIZE))
        pygame.draw.rect(screen, PLAYER_PANTS, (self.x + 4, self.y + BLOCK_SIZE * 1.5, 6, BLOCK_SIZE // 2))
        pygame.draw.rect(screen, PLAYER_PANTS, (self.x + self.width - 10, self.y + BLOCK_SIZE * 1.5, 6, BLOCK_SIZE // 2))
    
    def place_block(self, x, y):
        block_x = x // BLOCK_SIZE
        block_y = y // BLOCK_SIZE
        
        if 0 <= block_x < world_width and 0 <= block_y < world_height:
            if world[block_x][block_y] == AIR and self.inventory.get(self.selected_block, 0) > 0:
                world[block_x][block_y] = self.selected_block
                self.inventory[self.selected_block] -= 1
    
    def break_block(self, x, y):
        block_x = x // BLOCK_SIZE
        block_y = y // BLOCK_SIZE
        
        if 0 <= block_x < world_width and 0 <= block_y < world_height:
            block_type = world[block_x][block_y]
            if block_type != AIR:
                world[block_x][block_y] = AIR
                self.inventory[block_type] = self.inventory.get(block_type, 0) + 1

# Create player
player = Player(SCREEN_WIDTH // 2, 0)

# Game loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                player.jump()
            elif event.key == pygame.K_1:
                player.selected_block = GRASS
            elif event.key == pygame.K_2:
                player.selected_block = DIRT
            elif event.key == pygame.K_3:
                player.selected_block = STONE
            elif event.key == pygame.K_4:
                player.selected_block = COAL
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if event.button == 1:  # Left click
                player.break_block(mouse_x, mouse_y)
            elif event.button == 3:  # Right click
                player.place_block(mouse_x, mouse_y)
    
    # Handle movement
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player.move(-PLAYER_SPEED, 0)
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player.move(PLAYER_SPEED, 0)
    
    # Update player
    player.update()
    
    # Draw sky
    screen.fill(SKY_BLUE)
    
    # Draw world
    for x in range(world_width):
        for y in range(world_height):
            block_type = world[x][y]
            if block_type != AIR:
                rect = pygame.Rect(x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE)
                
                if block_type == GRASS:
                    pygame.draw.rect(screen, GRASS_GREEN, rect)
                    # Draw grass details
                    for i in range(0, BLOCK_SIZE, 4):
                        pygame.draw.line(screen, (20, 100, 20), 
                                        (x * BLOCK_SIZE + i, y * BLOCK_SIZE),
                                        (x * BLOCK_SIZE + i, y * BLOCK_SIZE + 4), 1)
                elif block_type == DIRT:
                    pygame.draw.rect(screen, DIRT_BROWN, rect)
                    # Draw dirt details
                    for i in range(0, BLOCK_SIZE, 6):
                        for j in range(0, BLOCK_SIZE, 6):
                            pygame.draw.rect(screen, (120, 60, 10), 
                                           (x * BLOCK_SIZE + i, y * BLOCK_SIZE + j, 2, 2))
                elif block_type == STONE:
                    pygame.draw.rect(screen, STONE_GRAY, rect)
                    # Draw stone details
                    for i in range(0, BLOCK_SIZE, 8):
                        for j in range(0, BLOCK_SIZE, 8):
                            pygame.draw.rect(screen, (100, 100, 100), 
                                           (x * BLOCK_SIZE + i, y * BLOCK_SIZE + j, 4, 4))
                elif block_type == COAL:
                    pygame.draw.rect(screen, COAL_BLACK, rect)
                    # Draw coal details
                    for i in range(0, BLOCK_SIZE, 8):
                        for j in range(0, BLOCK_SIZE, 8):
                            pygame.draw.rect(screen, (30, 30, 30), 
                                           (x * BLOCK_SIZE + i, y * BLOCK_SIZE + j, 3, 3))
                
                # Draw block borders
                pygame.draw.rect(screen, (0, 0, 0), rect, 1)
    
    # Draw player
    player.draw()
    
    # Draw UI
    font = pygame.font.SysFont(None, 24)
    
    # Draw inventory
    inventory_text = f"Selected: "
    if player.selected_block == GRASS:
        inventory_text += "Grass"
    elif player.selected_block == DIRT:
        inventory_text += "Dirt"
    elif player.selected_block == STONE:
        inventory_text += "Stone"
    elif player.selected_block == COAL:
        inventory_text += "Coal"
    
    text = font.render(inventory_text, True, (255, 255, 255))
    screen.blit(text, (10, 10))
    
    # Draw block counts
    y_offset = 40
    for block_type, count in player.inventory.items():
        if block_type == GRASS:
            block_name = "Grass"
            color = GRASS_GREEN
        elif block_type == DIRT:
            block_name = "Dirt"
            color = DIRT_BROWN
        elif block_type == STONE:
            block_name = "Stone"
            color = STONE_GRAY
        elif block_type == COAL:
            block_name = "Coal"
            color = COAL_BLACK
        else:
            continue
            
        text = font.render(f"{block_name}: {count}", True, color)
        screen.blit(text, (10, y_offset))
        y_offset += 25
    
    # Draw instructions
    instructions = [
        "Controls:",
        "WASD/Arrows: Move",
        "Space: Jump",
        "Left Click: Break block",
        "Right Click: Place block",
        "1-4: Select block type"
    ]
    
    y_offset = SCREEN_HEIGHT - 150
    for instruction in instructions:
        text = font.render(instruction, True, (255, 255, 255))
        screen.blit(text, (SCREEN_WIDTH - 200, y_offset))
        y_offset += 20
    
    # Update display
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()