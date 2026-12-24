<div align="center">

# swarm-herding-drone

**A handful of barking drones gathers a scattered herd and drives it into a pen.**

[![Language](https://img.shields.io/badge/Python-3-3776AB)](https://www.python.org/)
[![Control](https://img.shields.io/badge/Control-sliding_mode-1F6FEB)](control/control_law.py)
[![Learning](https://img.shields.io/badge/RL-PPO-8A63D2)](https://stable-baselines3.readthedocs.io/)
[![Based on](https://img.shields.io/badge/Paper-Drones_2022,_6(2),_29-D9772B)](https://www.mdpi.com/2504-446X/6/2/29)

<img src="docs/media/hero.webp" width="100%" alt="Four drones circle a spread-out flock of sheep on a meadow, press it into a tight group and push it into a fenced pen">

*100 sheep, 4 drones. A real run of the simulator, rendered in Blender, about 12× speed.*

</div>

Nobody tells the animals where to go. The drones only know **where the outline of the herd is**, and each animal
only knows that something loud is close. Everything else follows from that.

<img src="docs/media/numbers.svg" width="100%" alt="17 of 20 herds of 100 sheep penned by 4 drones, within 400 s; 112 s median time until every last sheep is in the pen; 20 of 20 with one more rule: gather again when the herd splits; 100 → 4 animals to drones, one outline to follow">

<div align="center">

[What it does](#what-it-does) · [How it works](#how-it-works) · [Does it work?](#does-it-work) · [Limits](#limits) · [Quick start](#quick-start)

</div>

---

## What it does

<img src="docs/media/phases.webp" width="100%" alt="Seen from above: first the drones surround the herd and shrink its outline, then they sweep along an arc behind it and push it to the pen">

<table>
<tr>
<td width="50%" valign="top"><b>1. Gather</b><br>The drones spread out around the herd, 3 m outside its outline, and press it together until every animal is within 7 m of the centre.</td>
<td width="50%" valign="top"><b>2. Drive</b><br>They line up behind the herd and sweep back and forth on an arc. The only quiet direction left is the one to the pen.</td>
</tr>
</table>

---

## How it works

<img src="docs/media/how-it-works.svg" width="100%" alt="The herd outline is turned into a flight path 3 metres outside it. While the herd is spread out the drones gather it from all sides; once it is compact they sweep behind it and drive it. Each drone gets a post, a sliding mode controller keeps it on the path, and the animals react.">

### Who decides what

| Question | Answered by | Because |
|---|---|---|
| Where is the herd? | convex hull of the animals | one outline is enough, no need to track individuals |
| Which drone flies to which post? | every possible assignment is compared | the longest flight should be as short as possible, without crossings |
| How does a drone stay on its path? | sliding mode control | it reacts to being off the path, whatever pushed it off |
| Gather or drive? | radius of the herd, 7 m | a loose herd falls apart when it is pushed |
| How hard to pull back to the path? | a fixed gain, or a PPO policy | the one number that is learned |

The animals follow a flocking model: cohesion, alignment and separation, plus panic when a drone barks nearby.
There are three profiles: `sheep`, `goats` and `cows`.

---

## Does it work?

Every bar is 20 random herds. A run counts only if **every** animal is in the pen within 400 simulated seconds.

<img src="docs/media/results.svg" width="100%" alt="Success rate by drone count: 2 drones 1 of 20, 3 drones 13, 4 drones 17, 5 drones 18. By species with 4 drones: sheep 17, goats 14, cows 19. By herd size: 25 sheep 14, 50 sheep 19, 100 sheep 17, 200 sheep 0.">

### What goes wrong, and what fixes it

In the failed runs, a few animals split off while the herd is being driven, and nobody goes back for them.
One more rule helps: **if the herd spreads out again, go back to gathering.**

<img src="docs/media/regroup.svg" width="100%" alt="Going back to gathering when the herd falls apart, herds penned out of 20: 100 sheep 17 to 20, 100 goats 14 to 19, 100 cows 19 to 20, 25 sheep 14 to 20">

The rule is an option of the benchmark (`--regroup 1.5`) and is not yet part of the simulator.

### Choices made by measuring

| Idea | Measured | Now |
|---|---|---|
| Learn the path gain with PPO | 13 of 40 herds penned, against 10–14 of 40 for constant gains | works, but **no better than a constant**; kept as an experiment |
| Fewer drones for 100 sheep | 1 of 20 with two, 13 of 20 with three | four is the default |
| A fifth drone | 18 of 20, median 95 s instead of 112 s | worth it if you have one |

The PPO comparison uses its training setup: 30 sheep and 150 s, which is why all numbers there are lower.

---

## Limits

- **It is a simulation.** Drones are points in 2D, and the controller is given the true position of every animal.
- **The pen has a fixed size.** 200 sheep are gathered well, but do not fit in a circle of 5 m radius: 0 of 20.
- **Small herds are harder than they look.** 25 sheep are penned in 14 of 20 runs; loose animals weigh more in a small group.
- **Posts are assigned by brute force**, which is fine for five drones and not for fifteen.

---

## Quick start

```bash
pip install -r requirements.txt
```

Watch it:

```bash
python3 main_swarm_sim.py
```

Repeat the measurements, without a window:

```bash
python3 tools/benchmark.py --animals 100 --drones 4 --seeds 20
```

```bash
python3 tools/benchmark.py --animals 100 --drones 4 --seeds 20 --regroup 1.5
```

<details>
<summary><b>Train and evaluate the PPO policy</b></summary>
<br>

The policy sees 21 numbers about the herd and the drones, and sets one gain between 0.1 and 5. It was trained for 2 million steps
in 8 parallel environments, with herds growing from 20 to 30 animals.

```bash
python3 herding_rl/train.py --timesteps 2000000
```

```bash
python3 herding_rl/evaluate.py --model models/gains_ppo/commander_ppo_final.zip --stats models/gains_ppo/vec_normalize_final.pkl --episodes 3 --no-video
```

</details>

<details>
<summary><b>What is where</b></summary>
<br>

| | |
|---|---|
| `main_swarm_sim.py` | the simulator: animals, settings (`SimConfig`), window |
| `control/swarm_control.py` | outline, posts, who flies where |
| `control/swarm_manager.py` | gather or drive |
| `control/control_law.py` | sliding mode control along the path |
| `herding_rl/` | the PPO environment, training and evaluation |
| `tools/benchmark.py` | many herds without a window, prints success rate and time |

</details>

---

## Credits

The method follows [*Robotic Herding of Farm Animals Using a Network of Barking Aerial Drones*](https://www.mdpi.com/2504-446X/6/2/29) (Drones 2022).
The animal and observation model is by [Mikens44](https://github.com/Mikens44).

---

<div align="center">

**More of my work**<br>
[drone-control](https://github.com/taliyuh/drone-control) · [semantic-grasp-sort](https://github.com/taliyuh/semantic-grasp-sort) · [moveit-servo-pose-tracking](https://github.com/taliyuh/moveit-servo-pose-tracking) · [tiago-collision-prediction](https://github.com/taliyuh/tiago-collision-prediction) · [lol-match-predictor](https://github.com/taliyuh/lol-match-predictor) · [ecg-signal-analyser](https://github.com/taliyuh/ecg-signal-analyser)

</div>
