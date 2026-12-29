"""Run Challenge B: python -m src.lora_demo

Change one setting at a time, for example:
  python -m src.lora_demo --r 4
  python -m src.lora_demo --lr 0.5
  python -m src.lora_demo --alpha 8
  python -m src.lora_demo --random-b
"""
import argparse

import numpy as np

from src.lora import count_params, init_lora, lora_forward, train_lora


def toy_task(d: int = 8, n: int = 200, seed: int = 42):
    """A frozen W and a target that needs a small (rank 1) change to W."""
    rng = np.random.default_rng(seed)
    W = rng.normal(0, 1, size=(d, d))
    u = rng.normal(0, 1, size=(d, 1))
    v = rng.normal(0, 1, size=(1, d))
    X = rng.normal(0, 1, size=(d, n))
    Y = (W + 0.5 * u @ v) @ X
    return W, X, Y


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--r", type=int, default=1)
    p.add_argument("--alpha", type=float, default=2.0)
    p.add_argument("--lr", type=float, default=0.05)
    p.add_argument("--steps", type=int, default=400)
    p.add_argument("--random-b", action="store_true")
    a = p.parse_args()

    full, lora = count_params(4096, 4096, 8)
    print(f"Real size, d=4096, r=8: full {full:,} numbers, LoRA {lora:,} numbers ({lora / full:.2%})")
    W, X, Y = toy_task()
    W_before = W.copy()
    full, lora = count_params(8, 8, a.r)
    print(f"Toy task, d=8, r={a.r}, alpha={a.alpha:g}, lr={a.lr:g}, B starts {'random' if a.random_b else 'at zero'}")
    print(f"Trainable: {lora} of {full} numbers")
    A0, B0 = init_lora(8, 8, a.r, random_b=a.random_b)
    print(f"Starts exactly like the frozen model: {np.allclose(lora_forward(W, A0, B0, X, a.alpha), W @ X)}")
    A, B, losses = train_lora(W, X, Y, r=a.r, alpha=a.alpha, lr=a.lr, steps=a.steps, random_b=a.random_b)
    marks = [s for s in (0, 10, 50, 100, 200, 400, a.steps) if s <= a.steps]
    print("Loss at step " + ", ".join(f"{s}: {losses[s]:.4f}" for s in sorted(set(marks))))
    print(f"W changed: {not np.array_equal(W, W_before)}")


if __name__ == "__main__":
    main()
