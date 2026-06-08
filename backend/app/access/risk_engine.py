def aggregate_signals(signals: dict) -> float:
    """Aggregate signals into a risk score between 0.0 and 1.0."""
    # placeholder aggregation: average of provided numeric signals
    nums = [v for v in signals.values() if isinstance(v, (int, float))]
    if not nums:
        return 0.0
    return min(1.0, sum(nums) / len(nums))
