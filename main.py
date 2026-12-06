import pygame
import math

pygame.init()
width = 800
height = 400
screen = pygame.display.set_mode((width,height))
pygame.display.set_caption('platformer')
clock = pygame.time.Clock()
default_font = pygame.font.Font(None,50)

player_position = pygame.math.Vector2(width//2,height)
player_rect = pygame.Rect(player_position, (30,30))
player_velocity = [0,0]
player_gravity = 1
player_jumpheight = 130 
player_jumpforce = math.sqrt(2 * player_gravity * player_jumpheight)
player_movespeed = 7
maxheight = 0

cameraborder = pygame.math.Vector2(100,0)

mouse_coord_1 = None
mouse_coord_2 = None

onGround = False
drawRect = False
mousePreview = False
buildMode = False

rectList = []

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and onGround:
                player_velocity[1] = -player_jumpforce
            if event.key == pygame.K_a:
                player_velocity[0] -= player_movespeed
            if event.key == pygame.K_d:
                player_velocity[0] += player_movespeed
            if event.key == pygame.K_g:
                buildMode = not buildMode
            if event.key == pygame.K_z:
                if buildMode and rectList:
                    rectList.pop(-1)
        if buildMode:
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_coord_1 = event.pos
            if event.type == pygame.MOUSEBUTTONUP:
                mouse_coord_2 = event.pos
                if mouse_coord_2 != mouse_coord_1:
                    drawRect = True
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_a:
                player_velocity[0] += player_movespeed
            if event.key == pygame.K_d:
                player_velocity[0] -= player_movespeed
    screen.fill('Black')
    
    # Debug print
    debug_text = default_font.render(str(
        [
            # player_velocity,
            # onGround,
            # maxheight,
            buildMode,
        ]
    ), False, 'White')
    debug_rect = debug_text.get_rect()
    debug_rect.midbottom = (width//2,height//2)
    screen.blit(debug_text,debug_rect)

    if drawRect:
        mouse_coord_1, mouse_coord_2 = (min(mouse_coord_1[0],mouse_coord_2[0]),min(mouse_coord_1[1],mouse_coord_2[1])), (max(mouse_coord_1[0],mouse_coord_2[0]),max(mouse_coord_1[1],mouse_coord_2[1]))
        mouse_coord_2 = (mouse_coord_2[0]-mouse_coord_1[0], mouse_coord_2[1]-mouse_coord_1[1])
        rectList.append(pygame.Rect(mouse_coord_1,mouse_coord_2))
        drawRect = False

    
    for rect in rectList:
        pygame.draw.rect(screen, 'Red', rect)

    # Player
    player_velocity[1] += player_gravity
    pygame.draw.rect(screen, 'Blue', player_rect)
    player_rect.x += player_velocity[0]
    for rect in rectList:
        if player_rect.colliderect(rect):
            if player_velocity[0] > 0:
                player_rect.right = rect.left
            elif player_velocity[0] < 0:
                player_rect.left = rect.right
    player_rect.y += round(player_velocity[1])
    onGround = False
    for rect in rectList:
        if player_rect.colliderect(rect):
            if player_velocity[1] > 0:
                player_rect.bottom = rect.top
                onGround = True
            elif player_velocity[1] < 0:
                player_rect.top = rect.bottom
            player_velocity[1] = 0
    if player_rect.bottom > height: player_rect.bottom, player_velocity[1], onGround = height, 0, True
    if player_rect.left < 0: player_rect.left = 0
    if player_rect.right > width: player_rect.right = width

    camera_delta_x = player_rect.x - width/2
    if abs(camera_delta_x) > cameraborder.x:
        if camera_delta_x < 0:
            camera_delta_x += cameraborder.x
        else:
            camera_delta_x -= cameraborder.x
        
        if mouse_coord_1:
            mouse_coord_1 = (mouse_coord_1[0]-camera_delta_x,mouse_coord_1[1])
        for rect in rectList+[player_rect]:
            rect.x -= camera_delta_x

    maxheight = max(maxheight,height-player_rect.bottom)

    pygame.display.update()
    clock.tick(60)

pygame.quit()
