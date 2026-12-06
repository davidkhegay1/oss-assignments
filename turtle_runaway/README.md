# Turtle Runaway

A chase game built on the given skeleton code. You are the **red** turtle; catch the **blue** one before the clock runs out, five stages in a row. The runner is always a little faster than you, so the **freeze blaster** that drops onto the arena is what makes it catchable.

![Turtle Runaway](turtle_runaway.png)

## How to run

```
python turtle_runaway.py
```

In Spyder the turtle window does not open with F5, so type this on the IPython console instead:

```
!python turtle_runaway.py
```

Only the Python standard library is used: `tkinter`, `turtle`, `random`, `math`, `time`.

## Controls

| Key | Action |
| --- | --- |
| Left / Right | Steer (your turtle always moves forward) |
| Space | Start / next stage |
| R | Restart after the game ends |
| Esc | Quit |

You cannot stop or reverse, and you turn 7 degrees per frame, so you have a real turning circle. Anticipating where the runner will go beats pointing straight at it.

---

## 1. Timer

A **countdown timer** sits in the top bar and turns red under 10 seconds.

The time left is computed from the wall clock rather than by counting frames, so it stays accurate even if a frame is late:

```python
self.deadline = time.time() + cfg['time']                 # when the stage starts
self.time_left = max(0.0, self.deadline - time.time())    # every frame
```

At zero the state becomes `'over'`. The limit shrinks from 40 seconds in stage 1 to 30 in stage 5, and leftover time turns into score.

## 2. Intelligent turtle

`SmartMover` replaces `RandomMover`. Rather than picking a random action each frame, it decides a direction from **two vectors** and then steers toward it.

**Flee vector** — a unit vector pointing straight away from the chaser:

```python
dx, dy = x - opp_pos[0], y - opp_pos[1]
dist = math.hypot(dx, dy)
fx, fy = dx / dist, dy / dist
```

**Wall vector** — fleeing on its own drives the runner into a corner where it is trivially trapped, so each wall pushes back once the runner comes within 110 pixels, with a force that grows as the wall gets closer:

```python
if x > ARENA - WALL_MAR:
    wx -= (x - (ARENA - WALL_MAR)) / WALL_MAR
```

**Blend and steer** — the two are added (the wall term weighted more heavily so it always wins near an edge), and the runner turns at most `max_turn` degrees per frame toward the result. The `(diff + 180) % 360 - 180` step maps any angle difference into −180…180 so it always turns the short way around:

```python
vx, vy = fx + wx * 2.2, fy + wy * 2.2
target = math.degrees(math.atan2(vy, vx))
diff = (target - self.heading() + 180) % 360 - 180
turn = clamp(diff, -self.max_turn, self.max_turn)
self.setheading(self.heading() + turn + random.uniform(-2, 2))
```

The small random term stops it being perfectly predictable. The turn limit is what makes it beatable: it steers faster than you but not instantly, so a well-timed cut-off still works.

## 3. Scoring system

| Component | Value |
| --- | --- |
| Catch bonus | 100 × stage number |
| Time bonus | 10 × seconds remaining |
| Clean catch | +150 if you caught it without using a blaster |

```python
gained = catch_pts + time_pts + clean_pts
```

Later stages are worth more and fast catches are worth much more. The clean-catch bonus is the interesting one: the blaster makes the stage much easier, so refusing it is a real risk-versus-reward decision rather than a free choice. The breakdown appears on the stage-clear screen, and the final total earns a rank of C, B, A or S.

## 4. Window title

Set to `Turtle Runaway`. Worth knowing: `TurtleScreen` has **no** `title()` method — only `turtle.Screen` does — so the obvious `screen.title('Turtle Runaway')` crashes. The title belongs to the Tk root window:

```python
root = tk.Tk()
root.title('Turtle Runaway')
```

## 5. Background and arena

A dark navy background with a filled, bordered arena drawn once by its own turtle, plus a circle marking the centre. The arena is drawn on a separate turtle from the HUD so that clearing the HUD every frame does not erase the background.

`screen.tracer(0)` turns off automatic redrawing and `screen.update()` is called once per frame, which removes the flicker you get from redrawing a HUD 20 times a second.

## 6. Stages

Five stages in one table. Each gives the runner more speed and sharper turns while the clock shrinks:

```python
STAGES = [
    {'time': 40, 'speed': 8.2, 'turn': 12},
    {'time': 38, 'speed': 8.6, 'turn': 15},
    {'time': 35, 'speed': 9.0, 'turn': 18},
    {'time': 32, 'speed': 9.4, 'turn': 21},
    {'time': 30, 'speed': 9.8, 'turn': 24},
]
```

Your own speed is a fixed 8.0, so **the runner is faster than you on every stage**. Keeping all the tuning in one table meant balancing the game never required touching the AI code.

---

## The freeze blaster

Five seconds into each stage a cyan star appears at a random spot and spins. Drive over it and the runner is slowed for exactly **six seconds** — slowed, not stopped:

```python
BLASTER_EFFECT  = 6.0       # Seconds the runner stays slowed
BLASTER_SLOW    = 0.45      # Slowed, not frozen
BLASTER_RESPAWN = 8.0       # Seconds before the next one appears
```

The effect is counted in **frames**, not wall-clock seconds, so its duration does not drift if a frame arrives late:

```python
def hit_by_blaster(self):
    self.slow_frames = int(BLASTER_EFFECT / DT)   # 6.0 / 0.05 = 120 frames
```

While it is active the runner turns pale cyan and the remaining time is shown at the top of the arena. A new blaster appears eight seconds after the last one is taken, so a long stage can give you two or three.

Measured on every stage, the runner keeps moving the whole time:

| Stage | Normal speed | Slowed speed | Your speed |
| --- | --- | --- | --- |
| 1 | 8.20 | 3.69 | 8.0 |
| 3 | 9.00 | 4.05 | 8.0 |
| 5 | 9.80 | 4.41 | 8.0 |

That is the whole design. Without the blaster the runner simply outruns you and you can only win by cutting it off against a wall. With it you get a six-second window where you are roughly twice its speed, which is enough to close a large gap — but only if you reach the blaster first, and taking it costs you the 150-point clean-catch bonus.

---

## Bugs fixed in the skeleton

**`drawer.undo()` cannot clear the display.** The original `step()` calls `undo()` once, but each frame performs three turtle actions (`penup`, `setpos`, `write`). Only the last one is undone, so the undo buffer grows every frame and a multi-line display is impossible. Replaced with `self.hud.clear()` on a turtle used only for the HUD.

**The turtles walk off the screen.** Nothing in the skeleton keeps them on the canvas, so the `RandomMover` eventually wanders away and never comes back. `keep_inside_arena()` clamps the position and reflects the heading off the wall (`h = 180 - h` for a vertical wall, `h = -h` for a horizontal one).

**The game never ends.** The skeleton computes `is_catched()` and prints it, but nothing happens either way and the loop runs forever. A catch or a timeout now moves the game to the next scene.

**Flicker.** Redrawing text every frame with the default renderer flickers badly; fixed with `tracer(0)` plus one `update()` per frame.

**`screen.title()` does not exist.** Covered above — it is the Tk root that gets the title.

---

## File structure

| Part | Responsibility |
| --- | --- |
| `STAGES` | All difficulty tuning in one table |
| `keep_inside_arena()` | Wall clamping and bouncing |
| `SmartMover` | The AI runner: flee/wall steering and the slow effect |
| `ManualMover` | The player's turtle |
| `RunawayGame` | Timer, blaster, scoring, scenes and drawing |
