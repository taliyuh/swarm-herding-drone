#!/usr/bin/env python3
"""Runs the herding simulation without a window over many seeds and reports how often, and how fast, every animal ends up in the pen."""
import argparse, contextlib, io, os, statistics, sys
from multiprocessing import Pool

os.environ["MPLBACKEND"] = "Agg"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from main_swarm_sim import ANIMAL_PROFILES, SimConfig, Simulation, herd_radius


def run(job):
    profile, animals, drones, regroup, limit, seed = job
    np.random.seed(seed)
    cfg = SimConfig(n_animals=animals, n_drones=drones)
    sim = Simulation(cfg, ANIMAL_PROFILES[profile])
    with contextlib.redirect_stdout(io.StringIO()):
        while sim.time < limit:
            pos = sim.herd.positions
            if regroup and sim.is_driving and herd_radius(pos, pos.mean(0)) > regroup * cfg.gathering_threshold_radius:
                sim.is_driving = False  # the herd fell apart: gather it again
            sim.step()
            if np.all(np.linalg.norm(sim.herd.positions - sim.goal, axis=1) <= cfg.success_radius):
                return sim.time
    return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--profile", choices=ANIMAL_PROFILES, default="sheep")
    ap.add_argument("--animals", type=int, default=100)
    ap.add_argument("--drones", type=int, default=4)
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--limit", type=float, default=400.0, help="simulated seconds")
    ap.add_argument("--regroup", type=float, default=0.0, metavar="X", help="go back to gathering when the herd radius exceeds X times the gathering threshold (0 = off)")
    a = ap.parse_args()
    with Pool() as pool:
        times = pool.map(run, [(a.profile, a.animals, a.drones, a.regroup, a.limit, s) for s in range(a.seeds)], chunksize=1)
    done = [t for t in times if t is not None]
    print(f"{a.animals} {a.profile}, {a.drones} drones: penned in {len(done)} of {a.seeds} runs" + (f", median {statistics.median(done):.0f} s" if done else ""))
