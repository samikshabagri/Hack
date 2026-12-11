"""SegmentCycle demo (with the SecondCharge evidence engine). Run:  streamlit run app.py"""

import pandas as pd
import streamlit as st

from renew.fleet import (BUS_MIN_SOH, CITY_PROJECTS, SAFETY_CHECKS, SECOND_LIFE_MIN_SOH,
                         allocate, demo_removed, flag, isolate, make_fleet, route,
                         swap_saving)
from renew.matcher import PROJECTS, RECORDS, REVIEW, Project, Record, compare, read_note

st.set_page_config(page_title="SegmentCycle", layout="wide")
st.title("SegmentCycle")
st.caption("Swappable bus battery segments. Sensor data decides which segment to replace, which "
           "health-matched used segment goes in, and where the old one goes next. "
           "Synthetic data for 100 buses; the hardware and safety steps are simulated.")

def render_renew():
    # ---------------- sidebar: projects and buffer ----------------
    with st.expander("Project needs and ageing buffer", expanded=False):
        st.markdown("**Projects**")
        projects = []
        for p in PROJECTS:
            need = st.number_input(f"{p.name} need (kWh)", 0.5, 20.0, p.need_kwh, 0.5)
            projects.append(Project(p.name, need, p.use))
        st.markdown("**Safety**")
        buffer_pct = st.slider("Ageing buffer (improved version only)", 0, 40, 0, 5,
                               help="Extra capacity kept in reserve because a used battery "
                                    "keeps losing capacity during its second life.")
        buffer = buffer_pct / 100

    out = compare(RECORDS, projects, buffer)
    s = out["summary"]

    # ---------------- headline numbers ----------------
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Baseline: sent to review", s["Baseline"]["to_review"])
    c2.metric("Baseline: matched on weak evidence", s["Baseline"]["matched_despite_gap"])
    c3.metric("Improved: sent to review", s["Improved"]["to_review"],
              s["Improved"]["to_review"] - s["Baseline"]["to_review"], delta_color="off")
    c4.metric("Improved: matched on weak evidence", s["Improved"]["matched_despite_gap"],
              s["Improved"]["matched_despite_gap"] - s["Baseline"]["matched_despite_gap"],
              delta_color="inverse")

    # ---------------- side-by-side table ----------------
    st.subheader("Both versions on the same records")
    rows = []
    for rec, b, i in zip(RECORDS, out["baseline"], out["improved"]):
        rows.append({
            "Record": rec.id,
            "Reported kWh": "missing" if rec.reported_kwh is None else f"{rec.reported_kwh}",
            "Intake note": rec.note,
            "Baseline": b.match,
            "Improved": i.status if i.match == REVIEW else f"{i.match}",
            "Changed": "⚠️ yes" if b.match != i.match else "",
        })
    st.dataframe(rows, hide_index=True, width="stretch")

    # ---------------- record detail ----------------
    st.subheader("Inspect a record")
    rid = st.selectbox("Record", [r.id for r in RECORDS], index=3)
    idx = [r.id for r in RECORDS].index(rid)
    rec, b, i = RECORDS[idx], out["baseline"][idx], out["improved"][idx]
    ev = read_note(rec.note)

    left, right = st.columns(2)
    with left:
        st.markdown("**Baseline** (trusts the reported number)")
        st.write(f"Suggestion: **{b.match}**")
        st.write(b.reason)
        if b.evidence_gap:
            st.error("Matched although the evidence is missing or conflicting.")
    with right:
        st.markdown("**Improved** (reads the evidence)")
        label = i.match if i.match == REVIEW else f"{i.match} ({i.status})"
        (st.success if i.status == "Match" else st.warning)(f"Suggestion: **{label}**")
        st.write(i.reason)
        st.info(f"Next step: {i.next_step}")

    with st.expander("Evidence read from the intake note"):
        st.write({
            "test report": "missing" if not ev.has_test_report else "on file / attached",
            "usage history": "missing" if not ev.has_usage_history else "not reported missing",
            "energy value in note": ev.note_kwh,
            "exact words": ev.note_quote,
        })
        if ev.note_kwh is not None and rec.reported_kwh is not None and ev.note_kwh != rec.reported_kwh:
            st.error(f"Discrepancy: record says {rec.reported_kwh} kWh, note says {ev.note_kwh} kWh "
                     f"(quoted: \"{ev.note_quote}\").")

    # ---------------- trade-off ----------------
    st.subheader("Where the tool changes its mind, and what that costs")
    if out["changed"]:
        for b2, i2 in out["changed"]:
            st.markdown(f"- **{b2.record_id}**: {b2.match} → **{i2.match}**. {i2.reason}")
        st.markdown(
            "**Trade-off.** The improved version matches fewer batteries and creates more "
            "review work (a capacity test costs time and money). In return, no project receives "
            "a battery the evidence cannot back up. For R-04 the baseline would give the tool "
            "library a 'backup' battery that may hold only 1.8 kWh, so it would fail during the "
            "outage it exists for. Both projects are still served, by R-01 and R-02, the two "
            "batteries with full evidence.")
    else:
        st.write("No differences with the current settings.")

    # ---------------- try your own ----------------
    with st.expander("Try a new record"):
        nid = st.text_input("ID", "R-07")
        nk = st.text_input("Reported kWh (blank if missing)", "3.0")
        nn = st.text_input("Intake note", "Attached report says 2.9 kWh")
        try:
            kwh = float(nk) if nk.strip() else None
            r = Record(nid, kwh, nn)
            o = compare([r], projects, buffer)
            st.write(f"Baseline: **{o['baseline'][0].match}**. Improved: **{o['improved'][0].match}**. "
                     f"{o['improved'][0].reason} Next: {o['improved'][0].next_step}")
        except ValueError:
            st.error("Reported kWh must be a number.")

fleet = make_fleet()
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["1 · Fleet health", "2 · Swap a segment", "3 · Where segments go",
     "4 · Evidence test (RENEW)", "5 · Business case"])

# ======================= 1. fleet health =======================
with tab1:
    horizon = st.slider("Ordering forecast horizon (months)", 1, 12, 6)
    now, soon = flag(fleet, horizon)
    on_bus = [s for s in fleet if s.bus]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Segments in service", len(on_bus))
    c2.metric(f"Replace now (< {BUS_MIN_SOH:.0f}% health)", len(now))
    c3.metric(f"Order for next {horizon} months", len(soon))
    c4.metric("Used segments in pool", sum(1 for s in fleet if s.bus is None))
    st.markdown("**Segment health per bus** (each row is one bus, five segments)")
    grid = {}
    for s in on_bus:
        grid.setdefault(s.bus, {})[s.id.split("/")[1]] = s.soh
    df = pd.DataFrame.from_dict(grid, orient="index")
    worst = df.min(axis=1).sort_values()
    show = st.radio("Show", ["Buses needing action", "All 100 buses"], horizontal=True)
    if show == "Buses needing action":
        df = df.loc[[b for b in worst.index if worst[b] < BUS_MIN_SOH]]
    else:
        df = df.loc[worst.index]
    st.dataframe(df.style.background_gradient(cmap="RdYlGn", vmin=65, vmax=100).format("{:.1f}"),
                 width="stretch", height=380)
    st.caption("One weak segment among healthy ones: today the whole pack is replaced. "
               "SegmentCycle replaces only that segment.")

# ======================= 2. swap =======================
with tab2:
    now, _ = flag(fleet)
    alloc = allocate(fleet, now)
    st.markdown("**Health-matched replacements, reserved from the pool**")
    st.dataframe([{
        "Worn segment": w.id, "Health %": w.soh, "Other 4 segments (avg)": t,
        "Replacement": p.id if p else "none within ±3 pts: order new",
        "Replacement health %": p.soh if p else None} for w, p, t in alloc],
        hide_index=True, width="stretch")
    st.markdown("---")
    pick = st.selectbox("Swap job", [w.id for w, _, _ in alloc])
    st.markdown("**Isolate segment** (simulation: no real high-voltage hardware)")
    checks = {c: st.checkbox(c, key=f"chk-{pick}-{c}") for c in SAFETY_CHECKS}
    fault = st.toggle("Simulate a stuck contactor", key=f"fault-{pick}")
    if st.button("Isolate segment", type="primary", key=f"iso-{pick}"):
        ok, msg = isolate(checks, contactors_open=not fault,
                          output_voltage=380.0 if fault else 0.0)
        (st.success if ok else st.error)(msg)
    st.caption("Safety comes from layers: app checks, contactors on both terminals, a 0 V check, "
               "and a manual service disconnect that splits the cells into blocks under 60 V. "
               "Every command is logged.")

# ======================= 3. routing =======================
with tab3:
    st.markdown(f"Removed segments arriving at the shared testing centre. Rules: ≥ {BUS_MIN_SOH:.0f}% "
                f"→ another bus · {SECOND_LIFE_MIN_SOH:.0f}–{BUS_MIN_SOH:.0f}% → city storage · "
                f"< {SECOND_LIFE_MIN_SOH:.0f}% or damaged → recycling · **missing or conflicting "
                "evidence → test first** (the SecondCharge rule).")
    st.caption("City projects: " + ", ".join(f"{p.name} ({p.need_kwh:.0f} kWh)" for p in CITY_PROJECTS))
    rows = []
    for seg in demo_removed():
        r = route(seg)
        rows.append({"Segment": seg.id,
                     "BMS health %": f"{seg.soh}" if seg.soh is not None else "missing",
                     "Bench test %": f"{seg.test_soh}" if seg.test_soh is not None else "-",
                     "History": "on file" if seg.history else "missing",
                     "Damaged": "yes" if seg.damaged else "",
                     "Goes to": r.destination, "Why": r.detail, "Next step": r.next_step})
    st.dataframe(rows, hide_index=True, width="stretch")
    st.info("OUT-04 is the key case: the BMS says 74% (city storage), the bench test says 52% "
            "(recycling). A simple rule would sell it as storage. We plan on the lower value and "
            "test first.")

# ======================= 4. RENEW evidence test =======================
with tab4:
    st.markdown("The evidence engine, tested on the RENEW brief's six fictional records: "
                "baseline vs improved.")
    render_renew()

# ======================= 5. business case =======================
with tab5:
    st.markdown("**Saving from one segment swap vs a whole new pack.** Every input is an "
                "assumption: replace it with a real quote before quoting the number.")
    a, b = st.columns(2)
    with a:
        pack = st.number_input("Pack size (kWh)", 100, 800, 400, 50)
        price = st.number_input("Battery price (€/kWh), assumption", 100, 1000, 400, 25)
        prem = st.slider("Extra cost of a segmented design", 0, 40, 15, 5) / 100
    with b:
        labour = st.number_input("Labour per segment swap (€)", 0, 5000, 600, 100)
        dt_full = st.number_input("Downtime, full pack (days)", 0.0, 60.0, 10.0, 1.0)
        bus_day = st.number_input("Cost of a bus off the road (€/day)", 0, 3000, 500, 50)
    s = swap_saving(pack, price, prem, labour, dt_full, 0.5, bus_day)
    m1, m2, m3 = st.columns(3)
    m1.metric("Whole pack + downtime", f"€{s['full_pack']:,}")
    m2.metric("One segment + labour", f"€{s['one_segment']:,}")
    m3.metric("Saving per event", f"€{s['saving']:,}", f"{s['saving_pct']}%")
    st.caption("Honest caveat: some operators already repair packs module by module, case by case. "
               "Our saving is largest against a whole-pack replacement; against ad-hoc module repair, "
               "the gain is in planning, downtime and second-life value.")


