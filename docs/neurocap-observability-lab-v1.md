# NeuroCap Research Studio 01: observability lab

**S0 synthetic only; no actual EEG, source localization, acquisition wiring, electrical safety or anatomical fit.** This is a companion to the assembly workbench, not a human-use design or a physiological forward solver.

## Run

From the repository root, on the branch containing this lab:

    cd cad/neurocap
    python -m http.server 8766 --bind 127.0.0.1

Open http://127.0.0.1:8766/observability.html in a modern browser. Return to the assembly from the link at the top. No CDN, uploads or dependencies are required. SHA-256 export uses the browser secure-context Web Crypto API (loopback). Run independent model regression tests with Node 20+ from the repository root:

    node --test cad/neurocap/observability.test.mjs

The tests are separate from the existing Python suite and have a dedicated Node 22 GitHub Actions workflow. Review its actual result before merge. Browser interaction, screenshots, full Python suite, OpenSCAD rendering and hardware remain unqualified in this increment.

## Model and contract

Read the versioned assembly manifest and match the millimeter, right-handed +x right, +y anterior, +z superior frame. Use the same ellipsoid equation and ear-center markers as the CAD generator. Reject incompatible geometry, site identity, evidence and electrical declarations; the lab is not a complete manifest security validator.

The four latent patterns A–D are arbitrary fractional ellipsoid coordinates, not anatomical regions. For each nominal site p and fictional latent point q, assign a dimensionless coefficient exp(-||p-q||^2/(2*w^2)), using a fixed spread w of 35, 60 or 95 mm. Subtract each pattern's mean across selected sites. This is a mathematical projection, **not** a specified hardware reference. A separate frontal nuisance point and scale illustrate a competing spatial pattern, not actual ocular or muscular artifacts; the nuisance does not alter the clean pair metrics.

Show the signed response matrix, top projection, cosine and Euclidean separation for six pairs. With N sites the centered space has at most N-1 dimensions; this is an upper bound, not numerical rank. Signed cosine ±1 implies collinearity. Euclidean separation depends on site count and scale, so do not rank layouts on this metric. No measured conductivities, dipoles, noise covariance, source inverse, decoding, anatomical mapping or contact model is present.

The JSON export includes the full scenario, exact source-manifest SHA-256, coordinates, assumptions and S0 restrictions. Hash is lineage, not authentication. Do not commit human scans or recordings.

## Next research gates

| Stage | Deliverable | Exit test |
| --- | --- | --- |
| 01 geometry/observability | This toy response laboratory | Deterministic metrics, explicit null cases, layout and frame consistency |
| 02 geometric uncertainty | Synthetic headform family, perturbation distributions, occlusion/clearance study | Report all failed fits, sensitivity intervals and mesh checks |
| 03 numerical forward model | Optional separately reviewed open spherical benchmark, then licensed BEM/FEM source-space adapter | Analytic comparisons, convergence, coordinate transforms and reference conventions |
| 04 bench digital twin | Nonhuman phantom/test-signal data contract, clocks, packet loss, scaling and independent hardware review | Known inputs and calibrated instrumentation, no human connection authorization |
| 05 multimodal replay | Synthetic task events, quality masks, explicit clock uncertainty, aligned timeline | Adversarial gap/reset/overlap cases and known-ground-truth replay |
| 06 scientific evaluation | Separately governed approved measurements and leakage-resistant session splits | Artifact and behavior-only baselines, held-out day performance, uncertainty and negative results |

Keep shared sensor identifiers and frame metadata from the assembly; keep scientific model configuration, experiment provenance and permissions separate. Real electrical engineering and human research require independent qualified review; never connect an unreviewed prototype to a person or modify protective equipment. No automatic promotion of evidence or agent-selected execution.

## Source and evidence

Local basis: [assembly workbench](neurocap-assembly-workbench-v1.md), [layout hypotheses](neurocap-sensor-layout-research-v1.md), [research contract](research-contract.md). The formula is an original toy Gaussian distance illustration, not a literature-based model of EEG. This lab introduces no physical claim and no public NeuroShield package module or agent operation. The mathematical bound is registered as C-NEUROCAP-OBS-001 via this protocol; the source files are cad/neurocap/observability.mjs and cad/neurocap/observability.test.mjs, which remain outside the deliberately narrow retrieval allowlist. Future physical assumptions require separate qualification.
