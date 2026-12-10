#!/usr/bin/env python3
"""Generate the simulated spectrum used by the minimal research loop example.

The values are produced by the closed-form expression below. They are simulated
data for exercising the pipeline and must never be presented as a measurement.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

# Simulated parameters; none of them describe a real instrument or discharge.
CENTER_A_NM = 505.0
CENTER_B_NM = 511.0
SIGMA_A_NM = 0.45
SIGMA_B_NM = 0.80
AMPLITUDE_A = 1.0
AMPLITUDE_B = 0.35
START_NM = 500.0
STOP_NM = 520.0
STEP_NM = 0.1


def intensity(wavelength: float) -> tuple[float, float]:
    a = AMPLITUDE_A * math.exp(-((wavelength - CENTER_A_NM) ** 2) / (2 * SIGMA_A_NM ** 2))
    b = AMPLITUDE_B * math.exp(-((wavelength - CENTER_B_NM) ** 2) / (2 * SIGMA_B_NM ** 2))
    return a, b


def rows() -> list[tuple[str, str, str]]:
    count = int(round((STOP_NM - START_NM) / STEP_NM)) + 1
    result = [("wavelength_nm", "simulated_component_a", "simulated_component_b")]
    for index in range(count):
        wavelength = round(START_NM + index * STEP_NM, 4)
        a, b = intensity(wavelength)
        result.append((f"{wavelength:.4f}", f"{a:.10f}", f"{b:.10f}"))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("simulated_spectrum.csv"))
    args = parser.parse_args()
    text = "\n".join(",".join(row) for row in rows()) + "\n"
    args.out.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
