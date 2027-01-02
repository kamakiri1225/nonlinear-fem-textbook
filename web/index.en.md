---
hide: [toc]
---

# {{NAME}}

This textbook goes step by step from structures to heat, vibration, nonlinear problems, and data assimilation. You write your own programs in Python, and check the answers with FrontISTR, an open-source structural analysis program.

## Courses by subject

{{章}}

## Simulation examples

<div class="cae-overview">
  <div><a href="assets/results/bracket.png"><img src="assets/results/bracket.png" alt="Bracket under a 50 N load — Stress rises at the bend and supports" width="900" height="675"></a><strong>Structural analysis</strong><span>Bracket under a 50 N load<br>Stress rises at the bend and supports</span><a href="assets/results/bracket.npz" download>Data (NPZ)</a></div>
  <div><a href="assets/results/sink.png"><img src="assets/results/sink.png" alt="Heat sink with a 30 W source — Peak temperature 68.9 °C" width="900" height="675"></a><strong>Heat transfer</strong><span>Heat sink with a 30 W source<br>Peak temperature 68.9 °C</span><a href="assets/results/sink.npz" download>Data (NPZ)</a></div>
  <div><a href="assets/results/pipe.png"><img src="assets/results/pipe.png" alt="8.5 s after admitting fluid at 300 °C — Compression inside, tension outside" width="900" height="675"></a><strong>Thermal stress</strong><span>8.5 s after admitting fluid at 300 °C<br>Compression inside, tension outside</span><a href="assets/results/pipe.npz" download>Data (NPZ)</a></div>
  <div><a href="assets/results/wake.png"><img src="assets/results/wake.png" alt="Flow past a cylinder at Re = 80 — Faster flow at the sides, vortices behind" width="900" height="675"></a><strong>Fluid dynamics</strong><span>Flow past a cylinder at Re = 80<br>Faster flow at the sides, vortices behind</span><a href="assets/results/wake.npz" download>Data (NPZ)</a></div>
  <div><a href="assets/results/impact.png"><img src="assets/results/impact.png" alt="Disk striking a wall at 10 m/s — High contact stress at 80 µs" width="900" height="675"></a><strong>Impact analysis</strong><span>Disk striking a wall at 10 m/s<br>High contact stress at 80 µs</span><a href="assets/results/impact.npz" download>Data (NPZ)</a></div>
  <div><a href="assets/results/coil.png"><img src="assets/results/coil.png" alt="21-turn air-core coil at 2 A — Center field 0.707 mT" width="900" height="675"></a><strong>Electromagnetics</strong><span>21-turn air-core coil at 2 A<br>Center field 0.707 mT</span><a href="assets/results/coil.npz" download>Data (NPZ)</a></div>
</div>

The bracket and heat sink use **FrontISTR** results. The pipe uses Python FEM results checked against FrontISTR. The flow, impact and magnetic fields are additional numerical examples computed in Python. Select any plot to enlarge it.

[Model inputs, checks and code (Japanese)]({{REPO}}/blob/main/tools/cover_results.md)

**What you need to know**: first-year university calculus and matrices. Every chapter follows the same order: a picture of the phenomenon, the equations, a hand calculation, Python, and a comparison with FrontISTR.

New to CAE? Start with the **[study plan](plan.md)**: one hour a day for 13 weeks, with one English sentence for each day.

!!! tip "Study English at the same time"
    Press the **🔊 Audio** button at the top right. Your browser reads the page aloud, one sentence at a time, and highlights the sentence. You can slow it down, or repeat one sentence. Press **日本語** at the top right to check the same section in Japanese.

!!! note "This is a first draft"
    If you find a mistake, please tell us in an [issue]({{REPO}}/issues). The labels inside the figures are in Japanese; a short word list follows each figure. Some chapters are only in Japanese for now.



Shapes and deformations in these pictures are exaggerated for explanation.

## Run the programs yourself

You do not need to install anything to read this book. The Python programs, the FrontISTR input files, and the instructions are on [GitHub]({{REPO}}).

The material values in the examples were chosen for explanation. Do not use them for design.
