"""The deterministic core. Pure functions, no clock, no randomness, no model.

Same board in, same plan out, every time. This package is the IP: it
computes value at risk, filters by hard constraints, scores with soft
preferences and writes the complete decision record per item. The LLM
never sets foot in here.
"""

from conductor.scorer.rank import rank

__all__ = ["rank"]
