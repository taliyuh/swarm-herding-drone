<div align="center">

# swarm-herding-drone

**A handful of barking drones gathers a scattered herd and drives it into a pen.**

[![Python 3](https://img.shields.io/badge/Python-3-705f29?style=flat-square&labelColor=1f2328)](https://www.python.org/)
[![Control sliding mode](https://img.shields.io/badge/Control-sliding_mode-705f29?style=flat-square&labelColor=1f2328)](control/control_law.py)
[![RL PPO](https://img.shields.io/badge/RL-PPO-705f29?style=flat-square&labelColor=1f2328)](https://stable-baselines3.readthedocs.io/)
[![Paper Drones 2022](https://img.shields.io/badge/Paper-Drones_2022-705f29?style=flat-square&labelColor=1f2328)](https://www.mdpi.com/2504-446X/6/2/29)

[How it works](#how-it-works) · [Results](#results) · [Limits](#limits) · [Quick start](#quick-start)

</div>

<img src="docs/media/hero.webp" width="100%" alt="Four drones circle a spread-out flock of sheep on a meadow, press it into a tight group and push it into a fenced pen">

<div align="center">

*100 sheep, 4 drones. A real run of the simulator, rendered in Blender, about 12× speed.*

</div>

Nobody tells the animals where to go. The drones only follow **the outline of the herd**, and each animal only knows that something loud is close.
Everything else follows from that.

---

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/system-dark.svg">
  <img src="docs/media/system-light.svg" width="100%" alt="Block diagram of the controller. The outline of the herd, plus 3 metres, is checked: if every animal is within 7 metres of the centre the drones drive from an arc behind the herd, otherwise they gather from all sides. Posts are assigned to drones, a sliding mode controller keeps each drone on its path, and the animals react to the barking. Their positions close the loop. An optional PPO policy sets one gain.">
</picture>

- **Posts.** Every possible assignment of drones to posts is compared. The longest flight should be as short as possible.
- **Paths.** Sliding mode control pulls a drone back to its path, whatever pushed it off. PPO can set the gain of that pull.
- **Animals.** A flocking model with cohesion, alignment, separation, and panic near a bark. There are `sheep`, `goats` and `cows`.

### Gather, then drive

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/phases-dark.webp">
  <img src="docs/media/phases-light.webp" width="100%" alt="Seen from above: first the drones surround the herd and shrink its outline until every animal is within 7 metres of the centre, then they sweep along an arc behind it and push it to the pen">
</picture>

A loose herd falls apart when it is pushed, so it is pressed together first. Then the drones sweep behind it, and the only quiet direction left is the one to the pen.

---

## Results

Every bar is 20 random herds. A run counts only if **every** animal is in the pen within 400 simulated seconds.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/results-dark.svg">
  <img src="docs/media/results-light.svg" width="100%" alt="Herds penned out of 20 with the median time. Drones: 2 pen 1, 3 pen 13, 4 pen 17, 5 pen 18. Species: sheep 17, goats 14, cows 19. Herd size: 25 sheep 14, 50 sheep 19, 100 sheep 17, 200 sheep none.">
</picture>

### What goes wrong, and what fixes it

In the failed runs, a few animals split off while the herd is being driven, and nobody goes back for them.
One more rule helps: **if the herd spreads out again, go back to gathering.**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/regroup-dark.svg">
  <img src="docs/media/regroup-light.svg" width="100%" alt="Herds penned out of 20 when the drones go back to gathering after a split: 100 sheep from 17 to 20, 100 goats from 14 to 19, 100 cows from 19 to 20, 25 sheep from 14 to 20.">
</picture>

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
[drone-control](https://github.com/taliyuh/drone-control) · [precise-manipulation](https://github.com/taliyuh/precise-manipulation) · [semantic-grasp-sort](https://github.com/taliyuh/semantic-grasp-sort) · [moveit-servo-pose-tracking](https://github.com/taliyuh/moveit-servo-pose-tracking) · [tiago-collision-prediction](https://github.com/taliyuh/tiago-collision-prediction) · [lol-match-predictor](https://github.com/taliyuh/lol-match-predictor) · [ecg-signal-analyser](https://github.com/taliyuh/ecg-signal-analyser)

</div>
