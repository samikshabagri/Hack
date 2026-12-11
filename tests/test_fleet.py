from renew.fleet import (SAFETY_CHECKS, allocate, demo_removed, flag, isolate,
                         make_fleet, route, swap_saving)


def test_flag_and_forecast():
    f = make_fleet()
    now, soon = flag(f)
    assert all(s.soh < 80 for s in now)
    assert all(s.soh >= 80 for s in soon)
    assert now and soon


def test_pool_segment_used_once_and_matched():
    f = make_fleet()
    now, _ = flag(f)
    alloc = allocate(f, now)
    picked = [p.id for _, p, _ in alloc if p]
    assert len(picked) == len(set(picked))
    for _, p, target in alloc:
        if p:
            assert abs(p.soh - target) <= 3


def test_routes_mirror_renew_evidence_rules():
    r = {x.segment: x.destination for x in map(route, demo_removed())}
    assert r["OUT-01"].startswith("Segment pool")
    assert r["OUT-02"].startswith("Second life")
    assert r["OUT-03"] == "Test first"   # history missing
    assert r["OUT-04"] == "Test first"   # BMS vs bench conflict
    assert r["OUT-05"] == "Test first"   # no value
    assert r["OUT-06"] == "Recycling"
    assert r["OUT-07"] == "Recycling"    # damaged


def test_isolate_gate():
    ok, _ = isolate({c: True for c in SAFETY_CHECKS})
    assert ok
    ok, msg = isolate({c: True for c in SAFETY_CHECKS[:-1]})
    assert not ok and "technician" in msg
    ok, msg = isolate({c: True for c in SAFETY_CHECKS}, output_voltage=380)
    assert not ok and "Fault" in msg


def test_swap_saving_positive():
    s = swap_saving()
    assert s["saving"] > 0 and s["one_segment"] < s["full_pack"]
