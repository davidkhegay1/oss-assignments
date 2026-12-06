import tkinter as tk
import turtle, random, math, time

CANVAS_W, CANVAS_H = 700, 700
ARENA        = 300
WALL_MAR     = 110
FRAME_MSEC   = 50
DT           = FRAME_MSEC / 1000.0

CHASER_SPEED = 8.0
CHASER_TURN  = 7
CATCH_RADIUS = 40

BLASTER_EFFECT  = 6.0       # Seconds the runner stays slowed
BLASTER_SLOW    = 0.45      # Slowed, not frozen
BLASTER_FIRST   = 5.0
BLASTER_RESPAWN = 8.0

BG_COLOR    = '#0b1f2d'
ARENA_COLOR = '#123f56'
LINE_COLOR  = '#2e6f8e'
TEXT_COLOR  = '#e8f4f8'
ACCENT      = '#ffd166'
DANGER      = '#ff5c5c'
ICE          = '#7fe3ff'
RUNNER_COLOR = '#1565ff'

FONT_HUGE = ('Arial', 28, 'bold')
FONT_MID  = ('Arial', 14, 'bold')

# The runner is always a little faster than you, so catching it by pure
# pursuit is hard: the blaster is what makes it catchable.
STAGES = [
    {'time': 40, 'speed': 8.2, 'turn': 12},
    {'time': 38, 'speed': 8.6, 'turn': 15},
    {'time': 35, 'speed': 9.0, 'turn': 18},
    {'time': 32, 'speed': 9.4, 'turn': 21},
    {'time': 30, 'speed': 9.8, 'turn': 24},
]

BLASTER_POLY = ((0, 12), (3, 3), (12, 0), (3, -3), (0, -12),
                (-3, -3), (-12, 0), (-3, 3))


def clamp(value, low, high):
    return max(low, min(high, value))

def keep_inside_arena(t):
    '''Keep the turtle inside the arena and bounce it off the wall.'''
    x, y = t.xcor(), t.ycor()
    nx, ny = clamp(x, -ARENA, ARENA), clamp(y, -ARENA, ARENA)
    if nx != x or ny != y:
        t.setpos(nx, ny)
        h = t.heading()
        if nx != x:
            h = 180 - h
        if ny != y:
            h = -h
        t.setheading(h % 360)


class SmartMover(turtle.RawTurtle):
    '''
    Replaces RandomMover. Instead of a random move each frame it steers with
    two vectors: one pointing away from the chaser, one pushing it off the
    walls so it does not trap itself in a corner.
    '''
    def __init__(self, canvas):
        super().__init__(canvas)
        self.shape('turtle')
        self.shapesize(1.4, 1.4)
        self.penup()
        self.speed(0)
        self.slow_frames = 0
        self.set_stage(STAGES[0])

    def set_stage(self, cfg):
        self.base_speed = cfg['speed']
        self.max_turn = cfg['turn']
        self.slow_frames = 0

    def hit_by_blaster(self):
        self.slow_frames = int(BLASTER_EFFECT / DT)

    def run_ai(self, opp_pos, opp_heading):
        x, y = self.xcor(), self.ycor()
        dx, dy = x - opp_pos[0], y - opp_pos[1]
        dist = math.hypot(dx, dy)

        # 1) Flee vector: a unit vector pointing away from the chaser
        if dist < 1e-6:
            rad = math.radians(self.heading())
            fx, fy = math.cos(rad), math.sin(rad)
        else:
            fx, fy = dx / dist, dy / dist

        # 2) Wall vector: pushes back toward the centre near each wall
        wx = wy = 0.0
        if x >  ARENA - WALL_MAR: wx -= (x - (ARENA - WALL_MAR)) / WALL_MAR
        if x < -ARENA + WALL_MAR: wx += ((-ARENA + WALL_MAR) - x) / WALL_MAR
        if y >  ARENA - WALL_MAR: wy -= (y - (ARENA - WALL_MAR)) / WALL_MAR
        if y < -ARENA + WALL_MAR: wy += ((-ARENA + WALL_MAR) - y) / WALL_MAR

        # 3) Blend and steer smoothly (at most 'max_turn' degrees per frame)
        vx, vy = fx + wx * 2.2, fy + wy * 2.2
        if abs(vx) > 1e-6 or abs(vy) > 1e-6:
            target = math.degrees(math.atan2(vy, vx))
            diff = (target - self.heading() + 180) % 360 - 180
            turn = clamp(diff, -self.max_turn, self.max_turn)
            self.setheading(self.heading() + turn + random.uniform(-2, 2))

        # 4) The blaster slows it down, it does not stop it
        if self.slow_frames > 0:
            self.slow_frames -= 1
            speed = self.base_speed * BLASTER_SLOW
            self.color(ICE)
        else:
            speed = self.base_speed
            self.color(RUNNER_COLOR)

        self.forward(speed)
        keep_inside_arena(self)


class ManualMover(turtle.RawTurtle):
    '''The player's turtle: always moving forward, steered left and right.'''
    def __init__(self, canvas, step_turn=CHASER_TURN):
        super().__init__(canvas)
        self.shape('turtle')
        self.shapesize(1.4, 1.4)
        self.color('red')
        self.penup()
        self.speed(0)
        self.step_turn = step_turn
        canvas.onkeypress(lambda: self.left(self.step_turn), 'Left')
        canvas.onkeypress(lambda: self.right(self.step_turn), 'Right')
        canvas.listen()

    def run_ai(self, opp_pos, opp_heading):
        self.forward(CHASER_SPEED)
        keep_inside_arena(self)


class RunawayGame:
    def __init__(self, canvas, runner, chaser):
        self.canvas = canvas
        self.runner = runner
        self.chaser = chaser

        self.arena = turtle.RawTurtle(canvas)      # Background, drawn once
        self.arena.hideturtle(); self.arena.penup(); self.arena.speed(0)
        self.hud = turtle.RawTurtle(canvas)        # Redrawn every frame
        self.hud.hideturtle(); self.hud.penup(); self.hud.speed(0)

        self.blaster = turtle.RawTurtle(canvas)    # The freeze blaster pickup
        self.blaster.shape('blaster')
        self.blaster.shapesize(1.4, 1.4, outline=3)
        self.blaster.fillcolor(ICE); self.blaster.pencolor('white')
        self.blaster.penup(); self.blaster.speed(0); self.blaster.hideturtle()

        canvas.onkeypress(self.on_space, 'space')
        canvas.onkeypress(self.restart, 'r')
        canvas.listen()

        self.draw_arena()
        self.restart()

    def restart(self):
        self.stage = 1
        self.score = 0
        self.report = []
        self.state = 'title'
        self.time_left = STAGES[0]['time']
        self.blasters_used = 0
        self.blaster.hideturtle()
        self.blaster_live = False
        self.runner.set_stage(STAGES[0])
        self.place_turtles()

    def on_space(self):
        if self.state == 'title':
            self.start()
        elif self.state == 'clear':
            self.stage += 1
            self.start()
        elif self.state in ('over', 'win'):
            self.restart()

    def place_turtles(self, init_dist=400):
        self.chaser.setpos(0, -init_dist / 2)
        self.chaser.setheading(90)
        self.runner.setpos(random.uniform(-100, 100), +init_dist / 2)
        self.runner.setheading(random.randint(0, 359))

    def start(self):
        cfg = STAGES[self.stage - 1]
        self.cfg = cfg
        self.runner.set_stage(cfg)
        self.place_turtles()
        self.blasters_used = 0
        self.blaster.hideturtle()
        self.blaster_live = False
        self.blaster_timer = BLASTER_FIRST / DT
        self.deadline = time.time() + cfg['time']
        self.time_left = cfg['time']
        self.state = 'play'

    def is_catched(self):
        p, q = self.runner.pos(), self.chaser.pos()
        dx, dy = p[0] - q[0], p[1] - q[1]
        return dx**2 + dy**2 < CATCH_RADIUS**2

    def update_blaster(self):
        '''Drop a blaster now and then, and pick it up when driven over.'''
        if self.blaster_live:
            self.blaster.setheading(self.blaster.heading() + 5)
            if self.chaser.distance(self.blaster) < 30:
                self.blaster_live = False
                self.blaster.hideturtle()
                self.blasters_used += 1
                self.runner.hit_by_blaster()
                self.blaster_timer = BLASTER_RESPAWN / DT
        else:
            self.blaster_timer -= 1
            if self.blaster_timer <= 0:
                x = random.uniform(-0.8, 0.8) * ARENA
                y = random.uniform(-0.8, 0.8) * ARENA
                self.blaster.setpos(x, y)
                self.blaster.showturtle()
                self.blaster_live = True

    def on_catch(self):
        catch_pts = 100 * self.stage
        time_pts  = int(self.time_left * 10)
        clean_pts = 150 if self.blasters_used == 0 else 0
        gained = catch_pts + time_pts + clean_pts
        self.score += gained
        self.report = [
            f'Catch bonus   + {catch_pts}',
            f'Time bonus    + {time_pts}   ({self.time_left:.1f} s left)',
            f'Clean catch   + {clean_pts}   (no blaster used)',
            f'Stage score   = {gained}',
        ]
        self.state = 'win' if self.stage >= len(STAGES) else 'clear'

    def step(self):
        if self.state == 'play':
            self.runner.run_ai(self.chaser.pos(), self.chaser.heading())
            self.chaser.run_ai(self.runner.pos(), self.runner.heading())
            self.time_left = max(0.0, self.deadline - time.time())
            self.update_blaster()
            if self.is_catched():
                self.on_catch()
            elif self.time_left <= 0:
                self.state = 'over'
        self.draw()
        self.canvas.update()
        self.canvas.ontimer(self.step, FRAME_MSEC)

    def draw_arena(self):
        a = self.arena
        a.pensize(4); a.pencolor(LINE_COLOR); a.fillcolor(ARENA_COLOR)
        a.goto(-ARENA, -ARENA); a.pendown(); a.begin_fill()
        for _ in range(4):
            a.forward(2 * ARENA); a.left(90)
        a.end_fill(); a.penup()
        a.pensize(1)
        a.goto(0, -30); a.pendown(); a.circle(30); a.penup()

    def banner(self, title, color, lines):
        h = self.hud
        h.pensize(3); h.pencolor(ACCENT); h.fillcolor('#0a2333')
        h.goto(-255, -140); h.pendown(); h.begin_fill()
        for side in (510, 290, 510, 290):
            h.forward(side); h.left(90)
        h.end_fill(); h.penup()
        h.pencolor(color)
        h.goto(0, 90); h.write(title, align='center', font=FONT_HUGE)
        h.pencolor(TEXT_COLOR)
        y = 40
        for line in lines:
            h.goto(0, y); h.write(line, align='center', font=FONT_MID)
            y -= 28

    def draw(self):
        h = self.hud
        h.clear()

        h.pencolor(TEXT_COLOR)
        h.goto(-ARENA, ARENA + 14)
        h.write(f'STAGE {self.stage} / {len(STAGES)}', align='left', font=FONT_MID)
        h.goto(ARENA, ARENA + 14)
        h.write(f'SCORE {self.score}', align='right', font=FONT_MID)
        h.pencolor(DANGER if self.time_left <= 10 else ACCENT)
        h.goto(0, ARENA + 12)
        h.write(f'{self.time_left:4.1f}', align='center', font=FONT_MID)

        if self.state == 'play':
            if self.runner.slow_frames > 0:
                h.pencolor(ICE)
                h.goto(0, ARENA - 26)
                h.write(f'RUNNER SLOWED  {self.runner.slow_frames * DT:.1f} s',
                        align='center', font=FONT_MID)
            elif self.blaster_live:
                h.pencolor(ICE)
                h.goto(0, ARENA - 26)
                h.write('FREEZE BLASTER - DRIVE OVER IT!',
                        align='center', font=FONT_MID)
            return

        if self.state == 'title':
            self.banner('TURTLE RUNAWAY', ACCENT, [
                'You are the RED turtle. Catch the BLUE one!',
                '',
                'Left / Right arrows steer. You always move forward.',
                'Drive over the FREEZE BLASTER to slow it for 6 s.',
                'It is faster than you on every stage, so the',
                'blaster is usually your best chance.',
                '',
                'Press SPACE to start',
            ])
        elif self.state == 'clear':
            self.banner(f'STAGE {self.stage} CLEAR!', '#7bed9f',
                        self.report + ['', 'Press SPACE for the next stage'])
        elif self.state == 'over':
            self.banner('TIME UP!', DANGER, [
                'The runner got away.',
                f'You reached stage {self.stage} of {len(STAGES)}.',
                f'Final score: {self.score}',
                '',
                'Press R to try again',
            ])
        elif self.state == 'win':
            rank = ('S' if self.score >= 3000 else
                    'A' if self.score >= 2200 else
                    'B' if self.score >= 1400 else 'C')
            self.banner('YOU WIN!', '#7bed9f', self.report + [
                '', f'FINAL SCORE {self.score}   -   RANK {rank}',
                'Press R to play again',
            ])


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Turtle Runaway')
    canvas = tk.Canvas(root, width=CANVAS_W, height=CANVAS_H)
    canvas.pack()
    screen = turtle.TurtleScreen(canvas)
    screen.bgcolor(BG_COLOR)
    screen.tracer(0)
    screen.register_shape('blaster', BLASTER_POLY)
    screen.onkeypress(root.destroy, 'Escape')

    runner = SmartMover(screen)
    chaser = ManualMover(screen)

    game = RunawayGame(screen, runner, chaser)
    game.step()
    screen.mainloop()