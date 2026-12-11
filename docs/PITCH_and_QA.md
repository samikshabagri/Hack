# Saturday: 5-minute pitch (MDU Challenge 2, 14:44–14:54), impact case and jury Q&A

## Slides and timing

| Time | Slide | Say this (roughly) |
|---|---|---|
| 0:00–0:40 | **1. Need** | "When one part of an electric bus battery wears out, operators often replace the whole pack. It's expensive, the bus sits idle for days, and healthy cells go to recycling. And when old batteries do get a second life, their records are often wrong. Here's one that says 74% healthy on the bus and 52% on the test bench." |
| 0:40–1:10 | **2. Approach** | "SegmentCycle: a bus battery in swappable segments, and an app that decides three things: which segment to replace, which used segment goes in, and where the old one goes next." |
| 1:10–3:10 | **LIVE DEMO** | ① Fleet health: 500 segments, 14 to replace now, 27 to order for the next 6 months. ② Swap: a health-matched replacement; the safety gate blocks a stuck contactor. ③ Where segments go: **OUT-04, test first, not sold blindly**. ④ Business case. |
| 3:10–3:50 | **3. Benefits** | "Operators replace about a fifth of a battery. In our illustrative estimate that's €37k instead of €165k, on assumed prices. The bus is back the next morning. Cities get certified, low-cost storage. Zero segments sent to second life on weak evidence." |
| 3:50–4:25 | **4. Competition and why now** | "Buses already have a BMS, but its data stays in the bus. Analytics firms diagnose but don't route. Second-life firms re-test whole packs by hand. From February 2027, the EU battery passport and replaceability rules make this the moment." |
| 4:25–5:00 | **5. Readiness map and next step** | "Software prototype at level 3–4, hardware still a concept. Next: a pilot with one depot's retiring packs and a city storage project." Close: **"Don't replace the battery. Replace the part that's tired, and give the rest a second life."** |

**Rules:** one presenter talks while one drives the demo. Rehearse to 4:30. The app runs locally, so it needs no Wi-Fi; keep screenshots as backup.

## Hard questions and answers

| Question | Answer |
|---|---|
| Buses already have several packs and a BMS. What's new? | The BMS data stays in each bus. We add fleet-wide health per segment, a forecast, health matching and evidence-aware second-life routing. The novelty is the decision layer. |
| How do you move energy from one segment to the others? | Through an active balancing circuit, or by discharging the segment into the depot grid or a load bank to 30% before the swap. We don't drain it to 0%, because that damages lithium cells. |
| Isn't an app that opens high-voltage switches dangerous? | The app only *authorises* the BMS procedure, on site, on the depot network, for a certified technician, after the checks pass. The real barrier is physical: a manual service disconnect splits the cells into blocks under 60 V. Every command is logged. |
| What if all five segments age together? | Then the forecast says "replace the pack", and the five go to second life as a matched set, with health records. |
| Is the 77% saving real? | It's illustrative, built on assumed prices that are shown in the app and adjustable. Our next step is a real quote. |
| Why would manufacturers agree? | EU replaceability rules, plus revenue from segment sales and health-based buy-back, plus recovered materials. |
| Why trust your second-life decisions? | Because the tool refuses to decide on weak evidence. On the RENEW test set: 2 blind matches → 0. |
| Have you talked to operators? | *(Get one real quote before Saturday.)* |
