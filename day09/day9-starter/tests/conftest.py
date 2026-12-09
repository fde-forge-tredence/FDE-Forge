"""Shared test data for Day 8. Built with plain pandas, so each test checks only its own function."""
import pandas as pd
import pytest


@pytest.fixture(scope="session")
def raw():
    train = pd.read_csv("data/raw/train_eda.csv", dtype={"StateHoliday": str})
    train["Date"] = pd.to_datetime(train["Date"], format="%Y-%m-%d")
    return train.merge(pd.read_csv("data/raw/store_eda.csv"), on="Store", how="left")


@pytest.fixture(scope="session")
def kept(raw):
    return raw[(raw["Open"] == 1) & (raw["Sales"] > 0)].copy()
