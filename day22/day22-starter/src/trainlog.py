"""Challenge C: read a fine-tuning log and pick the checkpoint to keep."""
import pandas as pd


def load_log(path) -> pd.DataFrame:
    """C1. Read the log CSV. It must have the columns epoch, train_loss, val_loss.

    Raise ValueError naming the missing columns if any are missing.
    Return the rows sorted by epoch.
    """
    # Your code goes here.
    raise NotImplementedError("C1")


def best_epoch(df: pd.DataFrame) -> int:
    """C2. Return the epoch with the lowest val_loss (the first one if there is a tie), as an int."""
    # Your code goes here.
    raise NotImplementedError("C2")


def overfit_epoch(df: pd.DataFrame):
    """C3. Return the first epoch where val_loss went UP and train_loss went DOWN, compared with
    the epoch before. Return None if that never happens. Return an int otherwise.
    """
    # Your code goes here.
    raise NotImplementedError("C3")
