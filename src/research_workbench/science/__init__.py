"""Scientific calculations with their reference relations.

Each module here is small and is checked in ``tests/scientific`` against
analytic results or exact SI constants, so a passing test means the relation
holds and not merely that the code agrees with itself.
"""

from . import lineshapes, spectra, uncertainty, units

__all__ = ["lineshapes", "spectra", "uncertainty", "units"]
