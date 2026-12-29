# Shower cap EEG · phantom design review

**S0 • digital prototype only.** No wet-rated hardware, acquisition firmware, electrical isolation assessment, ingress qualification, clinical claims or human-use protocol. Never put an ordinary EEG headset under a swim cap in a shower. All proposed wet experiments are confined to nonhuman fixtures in a qualified lab. Keep USB, chargers, tethered electronics and mains power away from spray. A battery and a seal alone do not establish safety.

## What earns a place in a morning routine?

The goal is a repeatable short recording on days when the wearer wants to keep hair dry. The cap covers the hair. It cannot support shampooing. The first decision is whether recording under spray adds enough usable data over a dry measurement immediately before the shower. If uptake or repeatability suffers, keep the liner and drop the wet enclosure.

A future interaction would have three steps. Align two ear landmarks and a center mark, wait for a contact indication, then let the device bank quiet intervals locally. Remove and dry before review. No phone handling, eye closure, balance tasks or prompts to stay in the shower longer. A failed session shows insufficient data with a reason. No brain health, stress or readiness score. Candidate usability targets are under 30 seconds to place, 60 seconds of accepted data within three minutes, and under one minute of active cleaning. None has been measured.

## Run the digital prototype

After installation from the repository root, choose new output paths.

    python -m neuroshield.shower --seed 42 --out ../shower.html
    python -m neuroshield.shower --seed 42 --out ../shower.json
    python -m unittest discover -s tests -p test_shower.py -v
    openscad -o ../phantom.stl cad/shower-phantom.scad

Open the generated HTML offline. The web file in source is a template. The optional OpenSCAD export is for visual inspection only. Set `view` to `exploded`, `stacked`, `section`, `carrier` or `shell`. The exploded gap defaults to 29 mm. Select `tip="wick"` or `tip="fingers"` for a solid insert or a nine-finger concept. The locator holes, perimeter ring, separate pod moisture indicator and flared drip edge are spatial placeholders. Parts can float or intersect. No assembly retention is modeled.

    openscad -D 'view="section"' -D 'tip="fingers"' -o ../section.stl cad/shower-phantom.scad

Dimensions are nominal packaging allowances in mm. The ellipsoid has semi-axes 84, 100 and 104. No anthropometry, compression, seam, wiring clearances, tolerances or fluid dynamics are solved.

## Revision 3 • dry liner and noise sensor isolation

Open **Dry liner & isolation** for the carrier and controlled tests. **Spray & replay** preserves the revision 2 study. The combined JSON schema is `shower.phantom.v3`. Existing block, benchmark and session fields retain their meaning. The new `liner` object carries site coordinates and path trials.

### Shared mechanical interface

    openscad -D 'platform="dry"' -D 'view="carrier"' -D 'show_coordinates=true' -o ../dry.stl cad/shower-phantom.scad
    openscad -D 'platform="dry"' -D 'view="section"' -o ../dry-section.stl cad/shower-phantom.scad

The dry carrier replaces the continuous inner dome with two longitudinal rails, three crossbars, a lower band, six insert collars, lateral mounting envelopes and an anterior index. It always uses the finger concept. The covered configuration keeps the original dome and inner lips. These are alternative carriers sharing nominal positions and recorder volume. They do not mechanically snap together. Select `platform="covered"` to restore the outer shell, leak indicators and shell sensor. The dry CAD omits the shell sensor. The isolation study represents a separate test fixture for candidate witness placements.

The default rails are 22 mm wide. Explore 18–28 mm in CAD. X increases toward the right label, Y toward the anterior index, Z toward the crown. The site angles are −47°, 10° and 49° about X after ±25° about Y on a unit sphere scaled to the phantom radii. The minimum nominal center spacing is 61.10 mm for the default 84 × 100 × 104 mm semi-axes. Use `show_coordinates=true` to compare the echoed centers with `liner.layout.sites` at default dimensions. The dashboard does not import modified CAD dimensions. Agreement between the formulas checks layout conventions only. Mechanical fit, material strain, retention, pressure, dry impedance, signal yield and tolerances remain unmeasured.

### Can a preflight test stop destructive subtraction?

[Isolation model](../src/neuroshield/liner.py) · [Common calibration](../src/neuroshield/phantom_signal.py) · [Regression tests](../tests/test_liner.py)

A witness is a separate sensor intended to pick up vibration alone. For each synthetic path and seed, sweep 7, 10 and 17 Hz before and after an independent combined trial. Each sweep measures silence, source alone and vibration alone. The screen receives measured amplitudes only. At every frequency require a quiet witness and source-only witness at or below 1 µV, a raw source response of 10–14 µV and vibration-only witness response of 3–5 µV. Incomplete sweeps and invalid numeric results fail. These illustrative thresholds were chosen around the simulated drives. They do not qualify a real sensor.

The combined one-second test mixes a 12 µV source and 4 µV disturbance at 10 Hz with random relative phase and independent Gaussian noise of 1 µV standard deviation per channel. The nominal witness observes the disturbance. Leakage adds half the source amplitude to that witness. The disconnected control retains sensor noise. Matched seeds keep raw data identical across paths. The independent broadband calibration supplies the subtraction gain and lag. The simulator computes diagnostic subtraction even on excluded trials to show its potential cost.

| Path, seeds 42–65 | Passed first sweep | Passed both | Errors above 1 µV among those passing both |
| --- | ---: | ---: | ---: |
| Isolated | 24 | 24 | 0 |
| Persistent leak | 0 | 0 | — |
| Reversed leakage phase at evaluation | 0 | 0 | — |
| Leak begins after preflight and persists | 24 | 0 | — |
| Leak only during the combined trial | 24 | 24 | 24 |
| Disconnected | 0 | 0 | — |

**Interpretation.** The transient and isolated cases have identical pre- and post-sweeps by construction. Any rule restricted to those inputs must make the same decision for both. With the transient leak, median absolute error rises from 2.63 µV raw to 6.02 µV after subtraction. With isolation the corrected median error is 0.11 µV. These are outcomes of a known mixture model. They give no estimate of real failure prevalence.

In each trial, `flags` controls the preflight-only result `released_uv`. For a retrospective decision, also require empty `post_flags`. The dashboard shows both denominators. Zero misses with zero accepted trials supplies no evidence of accuracy. `diagnostic_uv` is restricted to phantom inspection. Neither sweep can establish the origin of a signal during the intervening interval.

### Next decision

Prioritize a dry phantom comparison of two independent witness placements with simultaneous observation. Compare each witness, their disagreement and no subtraction. Include shared contamination as a negative control because two sensors can agree and still be wrong. Freeze the decision rule before changing the fixture, sweep frequency and source level. Report missed distortion and retained duration together. Preserve raw data and withhold uncertain corrections. Defer a powered wet prototype and all human testing.

## Revision 2 • what breaks under changing conditions?

The default report runs 13 conditions over 24 paired seeds (42–65). Use `--repeats 1` through `--repeats 100` to change the trial count. The original revision 2 payload is included in the combined report. The interactive assembly is a schematic. Open the SCAD file to review spatial relationships.

| Condition | Median raw error | Fixed subtraction | Pilot calibration | Interpretation |
| --- | ---: | ---: | ---: | --- |
| Dry | 0.12 | 0.12 | 0.12 | No witness energy |
| Mist | 2.21 | 0.33 | 0.15 | Favorable shared noise |
| Delayed spray | 1.71 | 0.83 | 0.14 | Pilot sees the same six-sample delay as the test |
| Gain drift | 3.68 | 2.12 | 1.79 | Changed gain invalidates the pilot |
| Target leakage | 2.21 | 5.42 | 5.96 | Subtraction destroys desired signal |
| Silent phantom | 3.18 | 0.41 | 0.20 | Residual artifact with no target |

Units are µV absolute error of the O-R 10 Hz peak estimate. The simulator knows the injected amplitude. The screen and estimator do not use it. The table reports 24 retained windows per listed row. Numbers describe these assumptions only. Each trial uses the same seed across conditions, so rows are paired. Varying noise seeds does not replicate diverse heads, fixtures or users.

### Two different calibration questions

**Within-condition comparison.** A separate source-off simulation supplies a broadband pilot with independent noise. Search integer lags 0–8 samples (0–32 ms), estimate the least-squares gain at each lag and select the smallest squared residual. Prefix delayed samples with zeros. The simulated pilot path has unity gain and the condition's delay. The gain-drift test changes the path to 1.8 after fitting. The leakage case adds 6 µV of the target to the witness alone. The fitting procedure cannot see the test target. It can still remove it. Compare the raw, fixed and fitted estimates on identical retained trials. The 95th percentile uses nearest rank and empty groups return null.

**Frozen session comparison.** Fit once at nominal lag zero and never recalibrate when the spray changes. One-second blocks contain fresh noise and restart the signal phase. This models decisions across windows, without continuous filter state. Each session starts with an independent alarm state. The controls use the same seed schedule. The session length stays at 180 seconds regardless of the benchmark repeat count.

| Scenario | Retained seconds | Retained seconds over 1 µV error |
| --- | ---: | ---: |
| Dry baseline | 180 | 0 |
| Spray routine | 94 | 1 |
| Ingress at second 53 | 30 | 0 |
| Target in witness during middle minute | 180 | 60 |

The spray script repeats 30 seconds mist, 5 turn, 10 jets, 10 delayed spray and 5 lift. The ingress script replaces second 53 of that script. A seal alarm excludes that block and all later blocks even after the input clears. The final scenario alternates 60 seconds each of mist, leakage and mist. Purple windows are errors observable with phantom truth only. They remain in the retained count. They are the strongest reason to keep a separate physical reference measurement in the bench plan.

### Quality and decision rules

The primary screen also excludes a flat witness during motion above 0.05 g. It can miss a disconnected sensor on a stationary fixture. Two exploratory review flags use sample standard deviation below 2.5 µV for first differences of the posterior channel contrast, or absolute correlation over 0.65 between first differences of the aligned witness and calibrated residual. Both thresholds were chosen after inspecting synthetic cases. They are unvalidated. Review windows remain in the paired comparison to expose errors and are excluded from the more conservative session count. Neither rule reliably catches target leakage.

JSON keys `raw_uv`, `accepted_uv` and `fitted_uv` hold raw, fixed and calibrated amplitudes respectively. Rejected windows retain diagnostic traces but corrected estimates are null. `benchmark` includes denominators, review counts, median, p95 and worst retained errors. `sessions` contains decisions, errors and reasons for each second. Do not import these simulated blocks into human data systems.

### Next design decisions

1. **Measure target rejection by the witness first.** On a dry instrumented phantom, independently vary the source and shell vibration. Compare a shell sensor, an electrically isolated dummy contact and no subtraction. Drive source-only, vibration-only, simultaneous and neither. Record transfer magnitude and phase across frequencies. Reject a placement if subtraction removes source energy even in still conditions.
2. **Test mechanical isolation separately.** Cross floating versus bonded shell with wick versus flexible fingers using the same carrier envelope. Repeat fixture reseating across hair inserts. Measure contact variation, changes in the shell-to-contact transfer path and pressure distribution. A contour or tip change cannot change simulator performance until physical data support that mapping.
3. **Keep a dry fallback.** Compare retained time and source fidelity against an equally long dry protocol. A cap that collects more contaminated minutes offers little value. Defer more channels, fNIRS, longitudinal biomarkers and real-time feedback until the wet enclosure adds reproducible value.
4. **Treat faults as a system.** Future bench instrumentation should distinguish leak, sensor disconnection and missing samples. A persistent alarm in software demonstrates a decision rule only. No electronics are shut off by this simulator.

## Proposed architecture and prototype parts list

| Part | Count | Function and first comparison |
| --- | ---: | --- |
| Blue outer dome | 1 | Deflect droplets with a replaceable smooth shell. Compare a floating dome against a bonded liner for transmission of impacts. |
| Teal inner carrier | 1 | Maintain contact independently of shell tension. Index lateral pads to ear landmarks. Compare two carrier tensions on hair inserts and record pressure distribution. |
| Gold contact and coral lip | 6 | Bilateral frontal, parietal and occipital targets. Compare flexible dry fingers with individual metered saline wicks. Keep any electrolyte local. Hair across a lip may wick water between sites. |
| Lateral pads | 2 | Reserve separate positions for reference and bias. Monitor both for faults. These are placeholders, with no drive circuit specified. |
| Orange perimeter and witness | 1 each | Detect fluid inside rim and measure shell vibration independently. Add a second leak indicator near the recorder. Test stuck and disconnected states. |
| Blue recorder envelope | 1 | Reserve room for local storage, common clock, motion sensor, analog front end and protected power. Replace volume assumptions after component and thermal review. |

Keep the shell and electronics mechanically separate from the electrodes. Give water an outward drainage path. Use removable contact inserts and an inspectable drying rack. Check retained moisture, detergent residue, hair snagging and seal fatigue. Compare standalone dry contacts with controlled semi-dry tips before accepting refill and cleaning costs. Shower water is an uncontrolled conductor and should never supply electrode electrolyte.

**Proposed recorder contract.** Six referenced inputs plus a physically isolated noise witness, synchronized motion and event flags. A candidate eight-input front end leaves one channel for a second witness. At 250 samples/s, eight packed 24-bit channels use 6,000 bytes/s or 1.08 MB over three minutes before motion, timing and metadata. Store monotonically numbered blocks, calibration ID, saturation, dropouts, contact estimates and seal state. Keep raw and derived data separate. Default to local retention with explicit export and deletion. No cloud dependency. Future firmware must lock out recording while charging, latch faults through the session, and require dry inspection after ingress. These controls are design requirements only.

## What the simulation actually measures

[Source](../src/neuroshield/shower.py) · [Dashboard](../src/neuroshield/web/shower.html) · [Tests](../tests/test_shower.py) · [Geometry](../cad/shower-phantom.scad)

Each block is an independent one-second counterfactual with matched pseudorandom draws for a given seed. JSON sites index traces_uv and contact_kohm. Sample i occurs at i/250 seconds. The posterior right target is 12 µV peak at 10 Hz, or zero for the silent control. The latter retains off-frequency background. The front and rear labels are schematic, with no anatomical localization. A 15–20 Hz background, Gaussian noise, motion and a spray witness mix linearly. The simulated spray drives the witness and deliberately includes 10 Hz contamination. Motion is a single synthetic axis in g. The bridge mixes the two posterior leads. Lift produces a flat trace. Ingress is an injected alarm flag. These cases do not predict spray pressure or electrode physics.

The screen never sees trial identity or injected amplitude. Reject on seal alarm, malformed dimensions or nonfinite traces, contact outside (0,100] kΩ, peak motion above 1 g, excursions above 100 µV peak-to-peak, flat traces or posterior correlation above 0.995. All cutoffs are illustrative. Correlation can reject genuine shared signals and miss partial bridges. Contact readings are supplied, not estimated.

For O-R, estimate peak amplitude as twice the magnitude of the 10 Hz Fourier coefficient divided by sample count. Subtract 0.85 times the witness waveform before the second estimate. The true simulated coupling is 1.0. Report null for rejected estimates and retain traces for review. This intentionally favorable shared-noise assumption says little about real electrodes. Test phase delay, changing gain and neural leakage into the witness before considering adaptive filtering.

At seed 42, the silent control passes the screen with about 2.65 µV raw and 0.48 µV residual at 10 Hz despite zero target. A spectral peak alone cannot establish neural origin. The simulation omits biological alpha, muscle, blinking, electrical reference contamination, continuous drift and physical firmware. Only the session replay latches ingress.

## Decision plan

1. **Dry negative controls.** Establish a calibrated nonhuman signal phantom with interchangeable hair density and texture. Randomize source-off, known tones away from 10 Hz and broadband replay. Compare with an independent reference. Record repeated removals and reseats as separate trials. Keep raw timing and failed runs.
2. **Passive spray rig.** Begin with unpowered dummy parts and moisture indicators. Vary angle, flow, temperature, detergent, motion and drying cycles separately. Inspect seams, pod and each island. Any fluid in the pod, unexpected bridge or missed leak stops progression for redesign. No wet powered work without independent electrical and enclosure review.
3. **Instrumented phantom only.** In an approved fixture compare dry, humidity, indirect spray and direct jets with identical injected sources. Cross shell design with contact type. Randomize order, reset moisture between trials, separate calibration fixtures from held-out units and freeze thresholds before evaluation. Include slipped reference, disconnected witness and vibration synchronized to the target.
4. **Predeclare engineering targets.** Preliminary goals on held-out fixtures are median absolute amplitude error under 1 µV for 12 µV input, 95th percentile residual under 1 µV on silent trials, and at least 60 accepted seconds per 180-second run. Count zero-yield runs as failures. Report errors and retention by condition, uncertainty across independent units, worst failures and raw versus corrected results. Missing estimates never count as zero error. Do not tune on the holdout.
5. **Decision.** If spray masks the source or fails to beat a dry routine on usable minutes per setup, prioritize the dry liner. Bench success cannot authorize a human trial. Independent electrical, battery, thermal, materials, hygiene, regulatory, privacy and ethics reviews precede any separate human research proposal.

## Expansion paths

- Reuse the liner for a dry daily baseline. Evaluate day-to-day placement repeatability before longitudinal interpretation.
- Add a nonhuman motion rig for sports headwear. Separate jaw-like vibration from sensor slip and compare witness-only, motion-only and combined rejection.
- Evaluate an around-ear insert if through-hair contacts dominate failures. Revalidate the outcome with the reduced spatial coverage.
- Build a local longitudinal viewer only after validating acquisition. Start with usable duration, missing days and contact drift. Keep any later physiological inference separate.

## Research grounding

- [Mobile EEG during swimming, 2024](https://doi.org/10.3389/fnhum.2024.1466853) used a sealed research setup and observed elevated noise. It does not establish consumer shower feasibility.
- [Porous semi-dry electrodes, 2016](https://doi.org/10.1016/j.snb.2016.06.045) motivate metered contact fluid. Seal performance remains unknown.
- [Dual-electrode motion artifact study, 2018](https://doi.org/10.1088/1741-2552/aad7d7) motivates a separate noise witness on a phantom. The simplified subtraction here is an independent illustrative model.
