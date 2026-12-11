"""SegmentCycle fleet logic: swappable bus battery segments.

Builds on the SecondCharge evidence rules in matcher.py:

* flag segments that cross the replacement threshold (now or soon)
* pick a health-matched replacement from the used-segment pool
* gate the "Isolate segment" command behind safety checks (simulation only)
* route every removed segment: another bus, city storage, recycling, or
  "test first" when its evidence is missing or conflicting

All numbers are fictional and every threshold is an assumption to tune.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from renew.matcher import Project, Record, evidence_based, REVIEW

# ---------------------------------------------------------------- assumptions
SEGMENTS_PER_BUS = 5
SEGMENT_KWH = 80.0          # nominal: a 400 kWh pack split into 5 segments
BUS_MIN_SOH = 80.0          # below this a segment leaves the bus (common EV end-of-life)
SECOND_LIFE_MIN_SOH = 60.0  # below this it goes to recycling
MATCH_TOLERANCE = 3.0       # replacement within ±3 SoH points of the four staying in

CITY_PROJECTS = [
    Project("Depot charger buffer", 55.0, "peak shaving for overnight charging"),
    Project("School solar storage", 40.0, "store midday solar for the afternoon"),
    Project("Library backup", 20.0, "backup power"),
]


@dataclass
class Segment:
    id: str
    bus: str | None          # None = in the used-segment pool
    soh: float | None        # state of health from the BMS, % of original capacity
    fade_per_month: float    # SoH points lost per month (from history)
    test_soh: float | None   # SoH from a bench test, if one exists
    history: bool            # usage history (cycles, temps, fast-charge share) on file
    damaged: bool = False

    @property
    def usable_kwh(self) -> float | None:
        return None if self.soh is None else round(SEGMENT_KWH * self.soh / 100, 1)

    def months_to_threshold(self) -> float | None:
        if self.soh is None or self.fade_per_month <= 0:
            return None
        return max(0.0, (self.soh - BUS_MIN_SOH) / self.fade_per_month)


# ---------------------------------------------------------------- synthetic fleet
def make_fleet(n_buses: int = 100, pool_size: int = 12, seed: int = 7) -> list[Segment]:
    rnd = random.Random(seed)
    segs: list[Segment] = []
    for b in range(1, n_buses + 1):
        bus = f"Bus-{b:03d}"
        age_soh = rnd.uniform(82, 99)            # how old this bus's pack is
        for s in range(1, SEGMENTS_PER_BUS + 1):
            soh = round(age_soh + rnd.gauss(0, 1.5), 1)
            if rnd.random() < 0.06:              # one segment ageing faster
                soh = round(soh - rnd.uniform(6, 16), 1)
            segs.append(Segment(f"{bus}/S{s}", bus, min(soh, 100.0),
                                round(rnd.uniform(0.15, 0.45), 2), None, True))
    for p in range(1, pool_size + 1):
        segs.append(Segment(f"POOL-{p:02d}", None, round(rnd.uniform(80, 95), 1),
                            round(rnd.uniform(0.15, 0.4), 2), None, True))
    return segs


def demo_removed() -> list[Segment]:
    """Removed segments arriving at the testing centre, with the same kinds of
    evidence problems as the RENEW records."""
    return [
        Segment("OUT-01", None, 84.0, 0.3, 83.5, True),
        Segment("OUT-02", None, 72.0, 0.4, 71.0, True),
        Segment("OUT-03", None, 66.0, 0.4, None, False),   # usage history missing
        Segment("OUT-04", None, 74.0, 0.4, 52.0, True),    # BMS and bench test disagree
        Segment("OUT-05", None, None, 0.4, None, True),    # no health value at all
        Segment("OUT-06", None, 45.0, 0.6, 44.0, True),
        Segment("OUT-07", None, 70.0, 0.4, 70.0, True, damaged=True),
    ]


# ---------------------------------------------------------------- decisions
def flag(segs: list[Segment], horizon_months: int = 6) -> tuple[list[Segment], list[Segment]]:
    """(replace now, replace within horizon): the ordering forecast."""
    on_bus = [s for s in segs if s.bus and s.soh is not None]
    now = [s for s in on_bus if s.soh < BUS_MIN_SOH]
    soon = [s for s in on_bus if s.soh >= BUS_MIN_SOH
            and (s.months_to_threshold() or 99) <= horizon_months]
    return now, soon


def best_match(segs: list[Segment], worn: Segment) -> tuple[Segment | None, float]:
    """Pool segment whose SoH is closest to the four segments staying in the bus."""
    staying = [s.soh for s in segs if s.bus == worn.bus and s.id != worn.id and s.soh]
    target = round(sum(staying) / len(staying), 1)
    pool = [s for s in segs if s.bus is None and s.soh is not None]
    if not pool:
        return None, target
    cand = min(pool, key=lambda s: abs(s.soh - target))
    return (cand if abs(cand.soh - target) <= MATCH_TOLERANCE else None), target


SAFETY_CHECKS = [
    "Bus parked, in neutral, parking brake on",
    "Charger unplugged, zero pack current",
    "Segment at ~30% storage charge",
    "Certified technician signed in on the depot network",
]


def isolate(checks: dict[str, bool], contactors_open: bool = True,
            output_voltage: float = 0.0) -> tuple[bool, str]:
    """Simulated gate for the 'Isolate segment' command."""
    missing = [c for c in SAFETY_CHECKS if not checks.get(c)]
    if missing:
        return False, "Blocked: " + "; ".join(missing)
    if not contactors_open or output_voltage > 1.0:
        return False, (f"Fault: contactors not confirmed open ({output_voltage:.0f} V at "
                       "output). Swap blocked.")
    return True, ("Isolated: contactors open, 0 V at output. Now pull the manual service "
                  "disconnect (blocks < 60 V). Bus locked out until the job is closed.")


@dataclass
class Route:
    segment: str
    destination: str
    detail: str
    next_step: str


def route(seg: Segment, projects: list[Project] = CITY_PROJECTS) -> Route:
    """Where a removed segment goes next. Uses the SecondCharge evidence rules
    for anything heading to second life."""
    if seg.damaged:
        return Route(seg.id, "Recycling", "Physical damage reported.",
                     "Send to a certified recycler; record materials recovered.")

    if seg.soh is None and seg.test_soh is None:
        return Route(seg.id, "Test first", "No health value from BMS or bench test.",
                     "Run a capacity test at the testing centre.")

    if (seg.soh is not None and seg.test_soh is not None
            and abs(seg.soh - seg.test_soh) > 5):
        low = min(seg.soh, seg.test_soh)
        return Route(seg.id, "Test first",
                     f"BMS says {seg.soh}% but the bench test says {seg.test_soh}%. "
                     f"Planning on {low}%.",
                     "Re-test; a large gap often means one weak module or a sensor fault.")

    soh = min(x for x in (seg.soh, seg.test_soh) if x is not None)

    if soh >= BUS_MIN_SOH:
        return Route(seg.id, "Segment pool (another bus)",
                     f"{soh}% health: still fit for driving.",
                     "Refurbish, then install in an older bus with similar health.")

    if soh < SECOND_LIFE_MIN_SOH:
        return Route(seg.id, "Recycling", f"{soh}% health: too worn for storage.",
                     "Send to a recycler; lithium, nickel, cobalt go back to the maker.")

    # second life: reuse SecondCharge's evidence-aware matcher
    kwh = round(SEGMENT_KWH * soh / 100, 1)
    note = "Test report and usage history on file" if seg.history else "Usage history missing"
    r = evidence_based(Record(seg.id, kwh, note), projects, buffer=0.0)
    if r.match == REVIEW:
        return Route(seg.id, "Test first", r.reason, r.next_step)
    return Route(seg.id, f"Second life: {r.match}", f"{soh}% health ≈ {kwh} kWh. {r.reason}",
                 r.next_step)


# ---------------------------------------------------------------- business case
def swap_saving(pack_kwh: float = 400, eur_per_kwh: float = 400,
                segment_premium: float = 0.15, labour_eur: float = 600,
                downtime_days_full: float = 10, downtime_days_seg: float = 0.5,
                eur_per_bus_day: float = 500) -> dict:
    """Illustrative saving from swapping one segment instead of the whole pack.
    Every default is an assumption to replace with a real quote."""
    full = pack_kwh * eur_per_kwh + downtime_days_full * eur_per_bus_day
    seg = (pack_kwh / SEGMENTS_PER_BUS) * eur_per_kwh * (1 + segment_premium) \
        + labour_eur + downtime_days_seg * eur_per_bus_day
    return {"full_pack": round(full), "one_segment": round(seg),
            "saving": round(full - seg), "saving_pct": round((full - seg) / full * 100)}


def allocate(segs: list[Segment], worn_list: list[Segment]) -> list[tuple[Segment, Segment | None, float]]:
    """Reserve pool segments for each worn segment, worst first; a pool segment
    is given out once. None means: no match within tolerance, order a new one."""
    pool = [s for s in segs if s.bus is None and s.soh is not None]
    out = []
    for worn in sorted(worn_list, key=lambda s: s.soh):
        staying = [s.soh for s in segs if s.bus == worn.bus and s.id != worn.id and s.soh]
        target = round(sum(staying) / len(staying), 1)
        cands = [p for p in pool if abs(p.soh - target) <= MATCH_TOLERANCE]
        pick = min(cands, key=lambda p: abs(p.soh - target)) if cands else None
        if pick:
            pool.remove(pick)
        out.append((worn, pick, target))
    return out
