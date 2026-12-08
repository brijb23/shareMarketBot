"""Pure data helpers used by the dashboard."""


INTEGRATED_DECISIONS = ("ACCUMULATE", "HOLD", "AVOID")


def normalize_trade_signal(value):
    """Normalize integrated trade signals, defaulting legacy rows to NONE."""
    return "BUY" if str(value or "").strip().upper() == "BUY" else "NONE"


def normalize_integrated_decision(value):
    """Normalize old enum-string and current bare decision labels."""
    label = str(value or "").strip().rsplit(".", 1)[-1].upper()
    return label if label in INTEGRATED_DECISIONS else None


def integrated_signal_summary(recommendations):
    """Count integrated decisions regardless of saved label format."""
    counts = {decision: 0 for decision in INTEGRATED_DECISIONS}
    for recommendation in recommendations:
        decision = normalize_integrated_decision(recommendation.get("decision"))
        if decision is not None:
            counts[decision] += 1
    return counts
