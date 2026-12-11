# SegmentCycle: Young InnoHack 2026 (MDU Challenge 2)

Swappable bus battery segments. Sensor data decides which segment to replace, which health-matched used segment goes in, and where the old one goes next: another bus, city energy storage or recycling. The second-life routing uses the **SecondCharge** evidence engine, built for the RENEW challenge: it never matches a battery on missing or conflicting evidence.

| File | What it is |
|---|---|
| [docs/NABC_submission.md](docs/NABC_submission.md) | **Friday submission** (merged SegmentCycle + SecondCharge): paste before 18:00 CET |
| [docs/readiness_map.md](docs/readiness_map.md) | **Friday submission**: innovation readiness map |
| [docs/MERGED_CONCEPT.md](docs/MERGED_CONCEPT.md) | How the two ideas merge, plus a judge's critique of SegmentCycle |
| [docs/PITCH_and_QA.md](docs/PITCH_and_QA.md) | Saturday 5-minute pitch script and jury Q&A |
| [docs/VERDICT.md](docs/VERDICT.md) · [docs/comparison_A4.pdf](docs/comparison_A4.pdf) | Comparison of all challenges |
| [docs/renew/](docs/renew/) | RENEW-only versions (backup) |
| `renew/fleet.py` | Fleet logic: flags, forecast, health matching, safety gate, routing, saving |
| `renew/matcher.py` | SecondCharge evidence rules (RENEW baseline vs improved) |
| `app.py` | Streamlit demo, 5 tabs |

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
python -m pytest -q tests      # 11 tests
```

All data is synthetic or fictional. The hardware and high-voltage steps are simulated. Prices are assumptions.
