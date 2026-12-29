"""Challenge B: LoRA from scratch with numpy. Already written for you: read it, run it, change it.

W stays frozen. Only the two small matrices A and B learn.
"""
import numpy as np


def init_lora(d_in: int, d_out: int, r: int, seed: int = 0, random_b: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """Make the two LoRA matrices.

    A has shape (r, d_in): small random numbers (seeded, so every laptop gets the same ones).
    B has shape (d_out, r): all zeros, so at the start B @ A adds nothing and the model is unchanged.
    random_b=True starts B with random numbers instead (used only for an experiment).
    """
    rng = np.random.default_rng(seed)
    A = rng.normal(0, 0.01, size=(r, d_in))
    B = rng.normal(0, 0.5, size=(d_out, r)) if random_b else np.zeros((d_out, r))
    return A, B


def lora_forward(W: np.ndarray, A: np.ndarray, B: np.ndarray, X: np.ndarray, alpha: float) -> np.ndarray:
    """Output = W @ X + (alpha / r) * (B @ (A @ X)).

    A @ X squeezes each input down to r numbers. B @ (...) expands them back.
    alpha / r is the volume knob for LoRA's push. X holds one input per column.
    """
    r = A.shape[0]
    return W @ X + (alpha / r) * (B @ (A @ X))


def count_params(d_in: int, d_out: int, r: int) -> tuple[int, int]:
    """Return (full, lora): numbers in W, and numbers in A plus B."""
    return d_out * d_in, r * d_in + d_out * r


def train_lora(W, X, Y, r, alpha, lr, steps, seed=0, random_b=False):
    """Train A and B so that lora_forward(W, A, B, X, alpha) gets close to Y. W is never changed.

    Each step: predict, measure the loss (mean squared error), work out the slopes for A and B,
    then nudge A and B against their slopes by lr. Returns (A, B, losses); losses has steps + 1 numbers.
    """
    A, B = init_lora(W.shape[1], W.shape[0], r, seed, random_b)
    s = alpha / r
    losses = []
    with np.errstate(all="ignore"):
        for _ in range(steps):
            pred = lora_forward(W, A, B, X, alpha)
            losses.append(float(np.mean((pred - Y) ** 2)))
            G = 2 * (pred - Y) / pred.size           # slope of the loss for each output number
            grad_B = s * G @ (A @ X).T
            grad_A = s * B.T @ G @ X.T
            A, B = A - lr * grad_A, B - lr * grad_B
        pred = lora_forward(W, A, B, X, alpha)
        losses.append(float(np.mean((pred - Y) ** 2)))
    return A, B, losses
