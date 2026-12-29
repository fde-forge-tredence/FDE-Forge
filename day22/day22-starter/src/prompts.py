"""The prompts the models see. Shared by the dataset, the compare script and the Colab notebook."""

SHORT_SYSTEM = "You are a Rossmann retail analyst. Write the weekly store note."

STYLE_RULES = (
    "Write one note of 60 words or fewer, in exactly this shape:\n"
    "Sales up|down X.X% week on week (last week to this week). Main cause: <cause>. Action: <action>.\n"
    "X.X is (this week - last week) / last week x 100, rounded to 1 decimal place.\n"
    "Pick the cause from the facts: open days, then promo days, then school holiday days. "
    "If none changed, say normal weekly swing.\n"
)

EXAMPLE_USER = (
    "Store 1, week of 2015-03-02.\n"
    "Sales this week: 27,000. Last week: 30,000.\n"
    "Open days: 6 this week, 6 last week.\n"
    "Promo days: 0 this week, 5 last week.\n"
    "School holiday days: 0 this week, 0 last week.\n"
    "Write the analyst note."
)
EXAMPLE_NOTE = (
    "Sales down 10.0% week on week (30,000 to 27,000). "
    "Main cause: fewer promo days (0 vs 5). Action: check the next promo week is booked."
)

LONG_SYSTEM = SHORT_SYSTEM + "\n\n" + STYLE_RULES + "\nExample question:\n" + EXAMPLE_USER + "\nExample note:\n" + EXAMPLE_NOTE


def user_prompt(f: dict) -> str:
    """The question for one store-week, built from its facts."""
    return (
        f"Store {f['store']}, week of {f['week_start']}.\n"
        f"Sales this week: {f['sales_this']:,}. Last week: {f['sales_last']:,}.\n"
        f"Open days: {f['open_this']} this week, {f['open_last']} last week.\n"
        f"Promo days: {f['promo_this']} this week, {f['promo_last']} last week.\n"
        f"School holiday days: {f['school_this']} this week, {f['school_last']} last week.\n"
        "Write the analyst note."
    )
