"""Turtle River Escape - Python Turtle Graphics obstacle avoidance game."""
import turtle
import random

WIDTH, HEIGHT = 760, 560
LEFT, RIGHT = -340, 340
BOTTOM, TOP = -205, 185
FPS = 25
GOAL = 30
MAX_LIVES = 3

screen = turtle.Screen()
screen.setup(WIDTH, HEIGHT)
screen.title('Turtle River Escape')
screen.bgcolor('#123c4a')
screen.tracer(0)

# 강 배경과 출발 구역
background = turtle.Turtle(visible=False)
background.speed(0)
background.penup()


def rectangle(x, y, w, h, color):
    background.goto(x, y)
    background.setheading(0)
    background.color(color)
    background.begin_fill()
    background.pendown()
    for side in (w, h, w, h):
        background.forward(side)
        background.left(90)
    background.end_fill()
    background.penup()


rectangle(-355, -220, 710, 420, '#287d93')
rectangle(-355, -220, 710, 54, '#367f68')
for y in (-130, -50, 30, 110):
    for x in range(-330, 330, 100):
        rectangle(x, y, 35, 2, '#4498a9')

# 주인공은 Turtle Graphics의 기본 거북이 모양을 사용한다.
player = turtle.Turtle('turtle')
player.penup()
player.color('#d5f5a6', '#5fc56c')
player.shapesize(1.35, 1.35, 2)

# 통나무 모양을 직접 등록한다. (별도 이미지 파일 불필요)
log_shape = turtle.Shape('compound')
log_shape.addcomponent(((-25,-10),(25,-10),(30,0),(25,10),(-25,10),(-30,0)), '#96613d', '#593d2b')
log_shape.addcomponent(((16,-9),(25,-9),(29,0),(25,9),(16,9)), '#ddb27a', '#593d2b')
log_shape.addcomponent(((-20,-4),(12,-4),(12,-2),(-20,-2)), '#c08a5c', '#c08a5c')
screen.register_shape('log', log_shape)
logs = []
for i in range(7):
    obstacle = turtle.Turtle('log', visible=False)
    obstacle.penup()
    # Turtle의 다각형 좌표계에 맞춰 통나무가 가로로 보이게 회전한다.
    obstacle.setheading(90)
    logs.append(obstacle)

hud = turtle.Turtle(visible=False)
hud.penup()
hud.color('white')
message = turtle.Turtle(visible=False)
message.penup()
message.color('#fff4c2')
footer = turtle.Turtle(visible=False)
footer.penup()
footer.color('#d8eff0')
footer.goto(0, -249)
footer.write('ARROWS: MOVE   |   SPACE: START / RESTART   |   ESC: QUIT', align='center', font=('Arial', 12, 'normal'))

state = 'ready'
frames = 0
lives = MAX_LIVES
invincible = 0


def draw_hud():
    hud.clear()
    hud.goto(-340, 238)
    hud.write('TURTLE RIVER ESCAPE', font=('Arial', 19, 'bold'))
    hud.goto(-340, 208)
    hud.write(f'TIME LEFT: {max(0, GOAL - frames // FPS):02d}s', font=('Arial', 13, 'bold'))
    hud.goto(340, 208)
    hud.write(f'LIVES: {lives} / {MAX_LIVES}', align='right', font=('Arial', 13, 'bold'))


def show_message(title, subtitle):
    message.clear()
    message.goto(0, 0)
    message.write(title, align='center', font=('Arial', 29, 'bold'))
    message.goto(0, -35)
    message.write(subtitle, align='center', font=('Arial', 15, 'bold'))


def reset_objects():
    player.goto(0, -190)
    player.setheading(90)
    player.showturtle()
    for i, obstacle in enumerate(logs):
        x = random.randint(-310, 310)
        obstacle.goto(x, 175 - i * 42)
        obstacle.showturtle()


def start_game():
    global state, frames, lives, invincible
    if state == 'playing':
        return
    state = 'playing'
    frames = 0
    lives = MAX_LIVES
    invincible = 0
    message.clear()
    reset_objects()
    draw_hud()
    screen.update()


def move(dx, dy, angle):
    if state != 'playing':
        return
    player.setheading(angle)
    x = max(LEFT, min(RIGHT, player.xcor() + dx))
    y = max(BOTTOM, min(TOP, player.ycor() + dy))
    player.goto(x, y)


def finish_game(win):
    global state
    state = 'win' if win else 'over'
    player.showturtle()
    for obstacle in logs:
        obstacle.hideturtle()
    draw_hud()
    if win:
        show_message('YOU WIN!', 'You survived 30 seconds. Press SPACE to play again.')
    else:
        show_message('GAME OVER', 'Press SPACE to try again.')


def update_game():
    global frames, lives, invincible
    if state != 'playing':
        return
    frames += 1
    speed = 3.0 + (frames // (FPS * 10)) * 1.4
    if invincible > 0:
        invincible -= 1
        if invincible % 8 < 4:
            player.hideturtle()
        else:
            player.showturtle()
    else:
        player.showturtle()

    for obstacle in logs:
        x = obstacle.xcor()
        y = obstacle.ycor() - speed
        if y < -220:
            x = random.randint(-310, 310)
            y = 195
        obstacle.goto(x, y)
        # 통나무와 거북이의 가로·세로 거리를 비교한다.
        if invincible == 0 and abs(player.xcor() - x) < 39 and abs(player.ycor() - y) < 22:
            lives -= 1
            invincible = FPS  # 1초 동안 중복 충돌 방지
            player.goto(0, -190)
            player.setheading(90)
            if lives == 0:
                finish_game(False)
                return
    draw_hud()
    if frames >= GOAL * FPS:
        finish_game(True)


def game_loop():
    update_game()
    screen.update()
    screen.ontimer(game_loop, 1000 // FPS)


def prepare():
    screen.onkeypress(lambda: move(-22, 0, 180), 'Left')
    screen.onkeypress(lambda: move(22, 0, 0), 'Right')
    screen.onkeypress(lambda: move(0, 22, 90), 'Up')
    screen.onkeypress(lambda: move(0, -22, 270), 'Down')
    screen.onkeypress(start_game, 'space')
    screen.onkeypress(screen.bye, 'Escape')
    screen.listen()
    reset_objects()
    for obstacle in logs:
        obstacle.hideturtle()
    draw_hud()
    show_message('RIVER ESCAPE', 'Avoid the drifting logs for 30 seconds. Press SPACE.')
    screen.update()


if __name__ == '__main__':
    prepare()
    game_loop()
    screen.mainloop()
