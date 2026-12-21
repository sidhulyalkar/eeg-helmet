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

Open the generated HTML offline. The web file in source is a template. The optional OpenSCAD export is for visual inspection only. Adjust gap from 25 to 0 for a stacked view. Dimensions are nominal packaging allowances in mm. The ellipsoid has semi-axes 84, 100 and 104. No anthropometry, compression, seam, wiring clearances, tolerances or fluid dynamics are solved.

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

Each block is an independent one-second counterfactual with matched pseudorandom draws for a given seed. JSON sites index traces_uv and contact_kohm. Sample i occurs at i/250 seconds. The posterior right target is 12 µV peak at 10 Hz, or zero for the silent control. The latter retains off-frequency background. The front and rear labels are schematic, with no anatomical localization. A 15–20 Hz background, Gaussian noise, motion and a spray witness mix linearly. The witness deliberately includes 10 Hz contamination. Motion is a single synthetic axis in g. The bridge mixes the two posterior leads. Lift produces a flat trace. Ingress is an injected alarm flag. These cases do not predict spray pressure or electrode physics.

The screen never sees trial identity or injected amplitude. Reject on seal alarm, malformed dimensions or nonfinite traces, contact outside (0,100] kΩ, peak motion above 1 g, excursions above 100 µV peak-to-peak, flat traces or posterior correlation above 0.995. All cutoffs are illustrative. Correlation can reject genuine shared signals and miss partial bridges. Contact readings are supplied, not estimated.

For O-R, estimate peak amplitude as twice the magnitude of the 10 Hz Fourier coefficient divided by sample count. Subtract 0.85 times the witness waveform before the second estimate. The true simulated coupling is 1.0. Report null for rejected estimates and retain traces for review. This intentionally favorable shared-noise assumption says little about real electrodes. Test phase delay, changing gain and neural leakage into the witness before considering adaptive filtering.

At seed 42, the silent control passes the screen with about 2.65 µV raw and 0.48 µV residual at 10 Hz despite zero target. A spectral peak alone cannot establish neural origin. The simulation does not model biological alpha, muscle, blinking, reference contamination, long-term drift or latched firmware states.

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
