"""Offline detector of the fixed patterns that SynthID leaves in AI-generated images.

Independent project; not made, endorsed or checked by Google. Detection only: nothing here
removes, weakens or adds a watermark.
"""

from synthid_detector.detector import Detector, PatternScore, Result, detect
from synthid_detector.patterns import Pattern, PatternSet, load_patterns

__version__ = "0.3.0"

__all__ = [
    "Detector",
    "Pattern",
    "PatternScore",
    "PatternSet",
    "Result",
    "__version__",
    "detect",
    "load_patterns",
]
