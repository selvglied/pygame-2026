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
player_lastposition = None
maxheight = 0

cameraborder = pygame.math.Vector2(width//3//2,0)

mouse_coord_1 = None
mouse_coord_2 = None

onGround = False
drawRect = False
mousePreview = False
buildMode = False
buildHazard = False
buildPreview = False
buildEnemy = False
buildEnemyExecute = False
loadPosition = False

platformList = []
hazardList = []
enemyList = []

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
                if buildMode:
                    buildHazard = False 
            if event.key == pygame.K_z:
                if buildMode and platformList:
                    platformList.pop(-1)
            if event.key == pygame.K_x:
                if buildMode and hazardList:
                    hazardList.pop(-1)
            if event.key == pygame.K_h:
                if buildMode:
                    buildEnemy = False
                    buildHazard = not buildHazard
            if event.key == pygame.K_j:
                if buildMode:
                    buildHazard = False
                    buildEnemy = not buildEnemy
            if event.key == pygame.K_s:
                player_lastposition = player_rect.center
            if event.key == pygame.K_e:
                loadPosition = True
        if buildMode:
            if event.type == pygame.MOUSEMOTION:
                mouse_coord_2 = event.pos
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_coord_1 = event.pos
                if buildEnemy:
                    buildEnemyExecute = True
                else:
                    buildPreview = True
            if event.type == pygame.MOUSEBUTTONUP:
                buildPreview = False
                if mouse_coord_2 != mouse_coord_1 and not buildEnemy:
                    drawRect = True
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_a:
                player_velocity[0] += player_movespeed
            if event.key == pygame.K_d:
                player_velocity[0] -= player_movespeed
    screen.fill('Black')
    
    if buildMode:
        color = 'green'
        if buildHazard: color = 'red'
        if buildEnemy: color = 'brown'
        pygame.draw.rect(screen,color,pygame.Rect((width*92//100,height*7//100),(30,30)))

    if buildPreview:
        pointlist = [
            (mouse_coord_1[0],mouse_coord_1[1]),
            (mouse_coord_1[0],mouse_coord_2[1]),
            (mouse_coord_2[0],mouse_coord_2[1]),
            (mouse_coord_2[0],mouse_coord_1[1]),
        ]
        for i in range(-1,3):
            pygame.draw.line(screen,'white',pointlist[i],pointlist[i+1])

    if buildEnemyExecute:
        enemyList.append(pygame.Rect(mouse_coord_1,(20,20)))
        enemyList[-1].center = mouse_coord_1
        buildEnemyExecute = False

    if drawRect:
        mouse_coord_1, mouse_coord_2 = (min(mouse_coord_1[0],mouse_coord_2[0]),min(mouse_coord_1[1],mouse_coord_2[1])), (max(mouse_coord_1[0],mouse_coord_2[0]),max(mouse_coord_1[1],mouse_coord_2[1]))
        mouse_coord_2 = (mouse_coord_2[0]-mouse_coord_1[0], mouse_coord_2[1]-mouse_coord_1[1])
        if buildHazard:
            hazardList.append(pygame.Rect(mouse_coord_1,mouse_coord_2))
        else:
            platformList.append(pygame.Rect(mouse_coord_1,mouse_coord_2))
        drawRect = False
    
    for enemy in enemyList:
        pygame.draw.rect(screen, 'brown', enemy)

    for rect in hazardList:
        pygame.draw.rect(screen, 'Red', rect)

    for rect in platformList:
        pygame.draw.rect(screen, 'Green', rect)

    player_velocity[1] += player_gravity
    pygame.draw.rect(screen, 'Blue', player_rect)
    player_rect.x += player_velocity[0]
    for rect in platformList:
        if player_rect.colliderect(rect):
            if player_velocity[0] > 0:
                player_rect.right = rect.left
            elif player_velocity[0] < 0:
                player_rect.left = rect.right
    player_rect.y += round(player_velocity[1])
    onGround = False
    for rect in platformList:
        if player_rect.colliderect(rect):
            if player_velocity[1] > 0:
                player_rect.bottom = rect.top
                onGround = True
            elif player_velocity[1] < 0:
                player_rect.top = rect.bottom
            player_velocity[1] = 0
    if player_rect.bottom > height: player_rect.bottom, player_velocity[1], onGround = height, 0, True
    if player_lastposition:
        for rect in hazardList:
            if player_rect.colliderect(rect):
                player_rect.center = player_lastposition
            

    if loadPosition and player_lastposition:
        player_rect.center = player_lastposition
        loadPosition = False

    camera_delta_x = player_rect.x - width/2
    if abs(camera_delta_x) > cameraborder.x:
        if camera_delta_x < 0:
            camera_delta_x += cameraborder.x
        else:
            camera_delta_x -= cameraborder.x
        
        if mouse_coord_1:
            mouse_coord_1 = (mouse_coord_1[0]-camera_delta_x,mouse_coord_1[1])
        if player_lastposition:
            player_lastposition = (player_lastposition[0]-camera_delta_x,player_lastposition[1])
        for rect in platformList+[player_rect]+hazardList+enemyList:
            rect.x -= camera_delta_x
        

    maxheight = max(maxheight,height-player_rect.bottom)

    pygame.display.update()
    clock.tick(60)

if platformList: print('PLATAFORMAS:')
for rect in platformList:
    print(f'{rect.topleft},{rect.size}')

if hazardList: print('PLATAFORMAS DO MAL:')
for rect in hazardList:
    print(f'{rect.topleft},{rect.size}')

pygame.quit()
