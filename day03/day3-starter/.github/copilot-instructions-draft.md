# Copilot instructions: Rossmann store-day table (Day 3)

## Data facts
Copilot cannot see the CSV files. Copy the exact column names from line 1 of each file.
TODO train columns (data/raw/train_sample.csv, line 1):
- Date is YYYY-MM-DD. Open is 1 or 0. Sales is a whole number in euros.

## Store file
Write the store columns exactly as they are spelled.
TODO store columns (data/raw/store_sample.csv, line 1):
- Blank cells are allowed in the competition columns. Never fill them with 0.

## Rules for code
Use pandas, type hints, and logging (no print).
TODO one rule about column names Copilot must follow:
- Raise DataQualityError (in src/prep.py) when a stop rule breaks.

## Scope
Tell Copilot which files it may change and which it must never change.
TODO one rule about which files Copilot may and may not edit:
