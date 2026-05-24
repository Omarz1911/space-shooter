import pygame
from random import randint, uniform

class Player(pygame.sprite.Sprite):
    def __init__(self, groups):
        super().__init__(groups)
        self.image = pygame.image.load("../images/player.png").convert_alpha()
        self.rect = self.image.get_frect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2))
        self.direction = pygame.Vector2()
        self.speed = 300
    
        # cooldown
        self.can_shoot = True
        self.laser_shoot_time = 0
        self.cooldown_duration = 400

        # mask
        self.mask = pygame.mask.from_surface(self.image)

    def laser_timer(self):
        if not self.can_shoot:
            current_time = pygame.time.get_ticks()
            if current_time - self.laser_shoot_time >= self.cooldown_duration:
                self.can_shoot = True

    def update(self, dt):
        keys = pygame.key.get_pressed()
        self.direction.x = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
        self.direction.y = int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP])
        self.direction = self.direction.normalize() if self.direction else self.direction
        self.rect.center += self.direction * self.speed * dt
        
        recent_keys = pygame.key.get_just_pressed()
        if recent_keys[pygame.K_SPACE] and self.can_shoot:
            Laser(laser_surf, self.rect.midtop, (all_sprites, laser_sprites))
            self.can_shoot = False
            self.laser_shoot_time = pygame.time.get_ticks()
            laser_sound.play()

        self.laser_timer()
    
class Star(pygame.sprite.Sprite):
    def __init__(self, groups, surf):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(center = (randint(0, WINDOW_WIDTH), randint(0, WINDOW_HEIGHT)))

class Laser(pygame.sprite.Sprite):
    def __init__(self, surf, pos, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(midbottom = pos)
    
    def update(self, dt):
        self.rect.centery -= 400 * dt
        if self.rect.bottom < 0:
            self.kill()

class Meteor(pygame.sprite.Sprite):
    def __init__(self,surf, pos, groups):
        super().__init__(groups)
        self.original_surf = surf
        self.image = self.original_surf
        self.rect = self.image.get_frect(center = pos)
        self.start_time = pygame.time.get_ticks()
        self.lifetime = 3000
        self.speed = randint(400, 500)
        self.direction = pygame.Vector2(uniform(-0.5, 0.5), 1)
        self.rotation_speed = randint(40,80)
        self.angle = 0
    def update(self, dt):
        self.rect.center += self.direction * self.speed * dt
        self.angle += self.rotation_speed* dt
        self.image = pygame.transform.rotozoom(self.original_surf, self.angle, 1)
        self.rect = self.image.get_frect(center = self.rect.center)
        if pygame.time.get_ticks() - self.start_time >= self.lifetime:
            self.kill()

class Explosions(pygame.sprite.Sprite):
    def __init__(self, frames, pos, groups):
        super().__init__(groups)
        self.frames = frames
        self.frame_index = 0
        self.image = frames[self.frame_index]
        self.rect = self.image.get_frect(center = pos)
        explosion_sound.play()

    def update(self, dt):
        self.frame_index += 30 * dt 
        if self.frame_index < len(self.frames):
            self.image = self.frames[int(self.frame_index)]
        else:
            self.kill()

def collisions():
    global game_active

    collision_sprites = pygame.sprite.spritecollide(player, meteor_sprites, True, pygame.sprite.collide_mask)
    if collision_sprites:
        game_active = False
        damage_sound.play()
        game_music.stop()
        
    for laser in laser_sprites:
        collided_sprites = pygame.sprite.spritecollide(laser, meteor_sprites, True)
        if collided_sprites:
            laser.kill()
            Explosions(explosion_frames, laser.rect.midtop, all_sprites)
            
def restart_game():
    global game_active, start_time  
    recent_keys = pygame.key.get_just_pressed()
    if recent_keys[pygame.K_SPACE]:
        for meteor in meteor_sprites:
            meteor.kill()
        for laser in laser_sprites:
            laser.kill()

        player.rect.center = (WINDOW_WIDTH/2, WINDOW_HEIGHT/2)
        start_time = pygame.time.get_ticks()

        game_music.play(-1)
        game_active = True

def display_score():
    current_time = (pygame.time.get_ticks() - start_time) // 100
    text_surf = font.render(str(current_time), True, (240,240,240))
    text_rect = text_surf.get_frect(midbottom = (WINDOW_WIDTH / 2, WINDOW_HEIGHT - 50))
    display_surface.blit(text_surf, text_rect)
    pygame.draw.rect(display_surface,(240,240,240), text_rect.inflate(20,10).move(0,-8), 5, 10)

# general setup
pygame.init()
WINDOW_WIDTH, WINDOW_HEIGHT = 1280,720
display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Space Shooter")
running = True
game_active = True
start_time = 0

clock = pygame.time.Clock()

# import
star_surf = pygame.image.load("../images/star.png")
meteor_surf = pygame.image.load("../images/meteor.png").convert_alpha()
laser_surf = pygame.image.load("../images/laser.png").convert_alpha()
font = pygame.font.Font("../images/Oxanium-Bold.ttf", 40)
explosion_frames = [pygame.image.load(f"../images/explosion/{i}.png").convert_alpha() for i in range(21)]
game_over_surf = font.render("GAME OVER", True, (240,240,240))
game_over_rect = game_over_surf.get_frect(center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2))
restart_surf = font.render("Press space to restart", True, (240,240,240))
restart_rect = restart_surf.get_frect(midtop = game_over_rect.midbottom)

laser_sound = pygame.mixer.Sound("../audio/laser.wav")
laser_sound.set_volume(0.06)

explosion_sound = pygame.mixer.Sound("../audio/explosion.wav")
explosion_sound.set_volume(0.06)

damage_sound = pygame.mixer.Sound("../audio/damage.ogg")
damage_sound.set_volume(0.06)

game_music = pygame.mixer.Sound("../audio/game_music.wav")
game_music.set_volume(0.06)
game_music.play(-1)

# sprites
all_sprites = pygame.sprite.Group()
meteor_sprites = pygame.sprite.Group()
laser_sprites = pygame.sprite.Group()
for i in range(20):
    Star(all_sprites, star_surf)
player = Player(all_sprites)

# custom events -> meteor event
meteor_event = pygame.event.custom_type()
pygame.time.set_timer(meteor_event, 500)

while running:
    dt = clock.tick() / 1000
    # event loop
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == meteor_event:
            x, y = randint(0, WINDOW_WIDTH), randint(-200, -100)
            Meteor(meteor_surf, (x,y), (all_sprites, meteor_sprites))
   
    if game_active:
        # update    
        all_sprites.update(dt)
        collisions()
    
        # draw the game
        display_surface.fill("#3a2e3f")
        all_sprites.draw(display_surface)
        display_score()
    else:
        display_surface.blit(game_over_surf, game_over_rect)
        display_surface.blit(restart_surf, restart_rect)
        restart_game()
    
    pygame.display.update()

pygame.quit()