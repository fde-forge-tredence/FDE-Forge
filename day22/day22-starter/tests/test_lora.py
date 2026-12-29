"""Acceptance tests for Challenge B (LoRA, pre-written: these pass from the start)."""
import numpy as np

from src.lora import count_params, init_lora, lora_forward, train_lora
from src.lora_demo import toy_task


def test_init_shapes_and_zero_B():
    A, B = init_lora(d_in=6, d_out=4, r=2, seed=0)
    assert A.shape == (2, 6) and B.shape == (4, 2)
    assert np.all(B == 0) and np.any(A != 0)


def test_forward_matches_worked_example():
    W = np.eye(4)
    A = np.array([[0.5, 0, 0, -1]])
    B = np.array([[1], [0], [2], [0]])
    x = np.array([[1], [2], [0], [1]])
    out = lora_forward(W, A, B, x, alpha=1)
    assert out.ravel().tolist() == [0.5, 2, -1, 1]


def test_forward_unchanged_at_start():
    W, X, _ = toy_task()
    A, B = init_lora(8, 8, 1)
    assert np.allclose(lora_forward(W, A, B, X, alpha=2), W @ X)


def test_count_params():
    assert count_params(4, 4, 1) == (16, 8)
    assert count_params(4096, 4096, 8) == (16_777_216, 65_536)


def test_train_lowers_loss_and_keeps_W():
    W, X, Y = toy_task()
    W0 = W.copy()
    A, B, losses = train_lora(W, X, Y, r=1, alpha=2.0, lr=0.05, steps=400)
    assert len(losses) == 401
    assert losses[-1] < 0.001 < losses[0]
    assert np.array_equal(W, W0)
