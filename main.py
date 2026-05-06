from ursina import *
import random

app = Ursina()

# Настройки окна
window.color = color.black
window.fps_counter.enabled = False
window.exit_button.visible = False

# Переменные
speed = 40
score = 0
game_over = False

# --- ОКРУЖЕНИЕ ---
Sky(color=color.black)
# Бесконечная сетка под дорогой для эффекта скорости
grid = Entity(model=Grid(20, 20), scale=100, rotation_x=90, color=color.azure, y=-0.1)

# Дорога с неоновыми краями
road = Entity(model='quad', scale=(12, 500), rotation_x=90, color=color.dark_gray)
left_border = Entity(model='cube', scale=(0.5, 0.1, 500), x=-6, color=color.cyan, glow=True)
right_border = Entity(model='cube', scale=(0.5, 0.1, 500), x=6, color=color.cyan, glow=True)

# --- BMW (Сборная модель с неоном) ---
player = Entity(model='cube', color=color.black, scale=(1.8, 0.7, 3.5), position=(0, 0.4, 0), collider='box')
# Кузовные части
Entity(parent=player, model='cube', color=color.black, scale=(0.9, 0.5, 1.1), position=(0, 0.4, 0.4))
# Неоновые фары
L_light = Entity(parent=player, model='cube', color=color.cyan, scale=(0.4, 0.2, 0.1), position=(-0.4, 0.2, 0.51))
R_light = Entity(parent=player, model='cube', color=color.cyan, scale=(0.4, 0.2, 0.1), position=(0.4, 0.2, 0.51))
# Задние огни
Entity(parent=player, model='cube', color=color.red, scale=(1.5, 0.1, 0.1), position=(0, 0.2, -0.51))

# Текст
score_text = Text(text=f'SCORE: {score}', position=(-0.8, 0.45), scale=2, color=color.cyan)

enemies = []

def spawn_traffic():
    if not game_over:
        lane = random.choice([-4, 0, 4])
        enemy = Entity(
            model='cube', color=color.magenta, scale=(1.8, 0.7, 3.5),
            position=(lane, 0.4, 200), collider='box'
        )
        # Добавляем "свечение" врагам
        Entity(parent=enemy, model='cube', color=color.white, scale=(0.4, 0.2, 0.1), position=(0.4, 0.2, -0.51))
        Entity(parent=enemy, model='cube', color=color.white, scale=(0.4, 0.2, 0.1), position=(-0.4, 0.2, -0.51))
        
        enemies.append(enemy)
        invoke(spawn_traffic, delay=max(0.4, 1.2 - (score / 500)))

spawn_traffic()

def update():
    global score, game_over, speed

    if game_over:
        return

    # Эффект движения сетки
    grid.z -= time.dt * speed
    if grid.z < -50: grid.z = 0

    # Управление с наклоном (эффект дрифта)
    steering = (held_keys['d'] - held_keys['a'])
    player.x += steering * time.dt * 15
    player.rotation_z = lerp(player.rotation_z, -steering * 15, time.dt * 5) # Наклон кузова
    player.x = clamp(player.x, -5, 5)

    # Движение врагов
    for enemy in enemies:
        enemy.z -= time.dt * (speed + 20)
        
        # Столкновение
        if player.intersects(enemy).hit:
            game_over = True
            player.shake()
            Text(text='WASTED\n[R] TO RESTART', origin=(0,0), scale=4, color=color.magenta)

        # Очки
        if enemy.z < -20:
            enemies.remove(enemy)
            destroy(enemy)
            score += 50
            score_text.text = f'SCORE: {score}'
            speed += 0.2

    # Динамическая камера
    camera.position = lerp(camera.position, (player.x * 0.5, 6, -15), time.dt * 3)
    camera.rotation_x = 15
    camera.fov = 90 + (speed / 10)

def input(key):
    if key == 'r' and game_over:
        import sys
        import os
        os.execl(sys.executable, sys.executable, *sys.argv)

app.run()
