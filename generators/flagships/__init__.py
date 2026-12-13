"""
Curated Flagship Engineering Guides Registry (27 Flagship Projects across 9 Domains).
"""

from .part1 import FLAGSHIPS_PART1
from .part2 import FLAGSHIPS_PART2
from .part3 import FLAGSHIPS_PART3

CURATED_FLAGSHIPS = {
    **FLAGSHIPS_PART1,
    **FLAGSHIPS_PART2,
    **FLAGSHIPS_PART3,
}
