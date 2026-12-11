# NABC: SegmentCycle (MDU Challenge 2: Old Bus Batteries, New Energy for Cities)

*Paste-ready for the form, due Friday 11 December, 18:00 CET.*

---

**Need**
Bus operators retire or replace a whole battery pack when only part of it has worn out. Fleets typically retire packs at about 70–80% of original capacity, even though most cells inside may still be healthy. The result: high cost (the battery is one of the most expensive parts of an electric bus), days of downtime waiting for a new pack, and healthy cells sent to recycling or left in storage because no one trusts their condition. The data exists, because each bus's battery management system measures its cells, but it stays inside the vehicle. When used batteries do reach second-life buyers, their records are often missing or contradictory. In our test set, one segment's onboard reading says 74% health while its bench test says 52%. Buyers have to take apart and re-test whole packs by hand, and that cost is a main reason second-life batteries are hard to sell.

**Approach**
SegmentCycle is a bus battery made of **five swappable segments**, each with its own sensors, plus a **fleet app** that turns the data into decisions:
1. **Fleet-wide health per segment**, with an ordering forecast showing which segments will need replacing in the coming months.
2. **Health-matched replacement:** the worn segment is swapped overnight for a tested used segment whose health matches the four staying in the bus.
3. **Safe swap:** the "Isolate segment" command only works when every safety check passes (bus parked, charger off, segment at 30% storage charge, certified technician on site). Contactors open, 0 V is confirmed, and a manual disconnect splits the cells into blocks under 60 V.
4. **Evidence-aware routing** (our SecondCharge engine): every removed segment goes to another bus, city energy storage or recycling. If its evidence is **missing or conflicting**, it is sent for testing first, never matched blindly, and the app names the exact next check.

Working prototype: a web app on synthetic data for 100 buses (fleet health, swap with safety gate, routing, business case), plus the RENEW six-record test showing zero matches on weak evidence.

**Benefits**
- **Operators:** replace about one-fifth of a battery instead of the whole pack. Illustrative estimate: about €37k instead of about €165k per event, a 77% saving, *on assumed prices to be verified*. The bus is back in service the next morning, and purchases are planned ahead.
- **Manufacturers:** sell segments, buy back retired ones at a health-based price, recover materials, and meet the EU replaceability and battery passport rules.
- **Cities and energy companies:** low-cost storage (school solar, depot charger buffers, backup power) from segments that each come with a trusted health record.
- **Environment:** healthy cells stay in use longer, and fewer new batteries are made per bus over its life.
- **Safety and trust:** in our test, 0 segments were sent to second life on missing or conflicting evidence. The simple rule would have sent 2.

**Competition**
- **Today's practice:** many e-buses already carry several battery packs, each with its own BMS, but the data stays in the bus. Some repairers swap modules case by case, without fleet-wide data or planning.
- **Battery analytics platforms** (e.g. TWAICE, ACCURE): strong diagnostics for large fleets and OEMs, but they don't design for swapping or route segments to a second life.
- **Second-life integrators** (e.g. Connected Energy, BeePlanet Factory): take apart and test whole packs by hand, which is slow and costly.
- **Why now:** under the EU Batteries Regulation, from **18 February 2027** EV and industrial batteries over 2 kWh need a **digital battery passport**, and batteries must be replaceable by an independent professional.

**Our difference:** health per segment across the fleet, health-matched swaps, a safety-gated isolation flow, and evidence-aware routing that turns retired segments into certified, ready-to-use city storage.
