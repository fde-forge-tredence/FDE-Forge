"""Run Challenge C: python -m src.read_log runs/sample/qlora_log.csv"""
import sys

from src.trainlog import best_epoch, load_log, overfit_epoch


def main(path: str) -> None:
    df = load_log(path)
    print(df.to_string(index=False))
    best = best_epoch(df)
    print(f"Best checkpoint: epoch {best} (val_loss {df.loc[df['epoch'] == best, 'val_loss'].iloc[0]:.2f})")
    over = overfit_epoch(df)
    print("Overfitting starts: " + (f"epoch {over}" if over is not None else "not seen"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "runs/sample/qlora_log.csv")
