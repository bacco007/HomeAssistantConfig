"""Read the original BoM design rainfall depth exports."""

import csv
from dataclasses import dataclass
from math import expm1, isclose, isfinite, log1p
from pathlib import Path

from .const import DURATIONS

DATA_PATH = Path(__file__).parent / "data"


@dataclass(frozen=True)
class Threshold:
    depth: float
    label: str
    ey: float
    tier: str

    @property
    def aep(self) -> float:
        """Annual probability as a percentage."""
        return round(-100 * expm1(-self.ey), 6)


def load_tables(path=DATA_PATH):
    """Load and validate all duration rows and frequency columns."""
    tables = {duration: [] for duration in DURATIONS}
    for filename in ("very_frequent", "ifds", "rare"):
        seen = set()
        with (path / f"{filename}.csv").open(encoding="utf-8-sig", newline="") as file:
            rows = csv.reader(file)
            headers = next(row[2:] for row in rows if row[:2] == ["Duration", "Duration in min"])
            for row in rows:
                if len(row) < 2 or not row[1].strip().isdigit():
                    continue
                duration = int(row[1])
                if duration not in tables:
                    continue
                if duration in seen or len(row[2:]) != len(headers):
                    raise ValueError(f"Invalid {duration}-minute row in {filename}")
                seen.add(duration)
                previous = 0.0
                for header, cell in zip(headers, row[2:], strict=True):
                    depth = float(cell)
                    if not isfinite(depth) or depth < previous or depth <= 0:
                        raise ValueError(f"Invalid BoM depth in {filename}: {row}")
                    previous = depth
                    if filename == "very_frequent":
                        ey = float(header.removesuffix("EY"))
                        label = f"{ey:g} EY"
                    elif filename == "ifds":
                        ey = -log1p(-float(header.removesuffix("%")) / 100)
                        label = f"{header} AEP"
                    else:
                        ey = -log1p(-1 / int(header.removeprefix("1 in ")))
                        label = f"{header} AEP"
                    if not isfinite(ey) or ey <= 0:
                        raise ValueError(f"Invalid BoM frequency: {header}")
                    tables[duration].append(Threshold(depth, label, ey, filename))
        if seen != set(DURATIONS):
            raise ValueError(f"Missing durations in {filename}: {set(DURATIONS) - seen}")
    # BoM publishes 1 EY and 63.2% at the same depths and 1% in both AEP files.
    # At an equal depth, prefer the standard IFD label when those columns overlap.
    for duration, thresholds in tables.items():
        tables[duration] = tuple(sorted(
            thresholds, key=lambda item: (item.depth, -item.ey, item.tier == "ifds")
        ))
    return tables


def classify(thresholds, depth):
    """Return the highest design depth met or exceeded, without interpolation."""
    for threshold in reversed(thresholds):
        if depth >= threshold.depth or isclose(depth, threshold.depth, rel_tol=0, abs_tol=1e-9):
            return threshold
    return None
