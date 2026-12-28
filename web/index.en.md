---
hide: [toc]
---

# {{NAME}}

This textbook goes step by step from structures to heat, vibration, nonlinear problems, and data assimilation. You write your own programs in Python, and check the answers with FrontISTR, an open-source structural analysis program.

<div class="cae-overview">
  <div><img src="assets/cae/stress.svg" alt="Stress in a plate under tension" width="320" height="170"><strong>Structural analysis</strong><span>Where does stress concentrate?</span></div>
  <div><img src="assets/cae/heat.svg" alt="Temperature across cooling fins" width="320" height="170"><strong>Heat transfer</strong><span>Where is the heat sink hottest?</span></div>
  <div><img src="assets/cae/warp.svg" alt="Bonded strip before and after heating" width="320" height="170"><strong>Thermal stress</strong><span>How far does a heated strip bend?</span></div>
  <div><img src="assets/cae/flow.svg" alt="Streamlines around an airfoil" width="320" height="170"><strong>Fluid dynamics</strong><span>Where does air speed up?</span></div>
  <div><img src="assets/cae/impact.svg" alt="Thin tube folding against a wall" width="320" height="170"><strong>Crash analysis</strong><span>How does a tube collapse on impact?</span></div>
  <div><img src="assets/cae/magnet.svg" alt="Magnetic field lines around a coil" width="320" height="170"><strong>Electromagnetics</strong><span>Where is the magnetic field strongest?</span></div>
</div>

These illustrations show examples of CAE applications. The first exercise in this book is to predict how far a shelf bends under the weight of books.

**What you need to know**: first-year university calculus and matrices. Every chapter follows the same order: a picture of the phenomenon, the equations, a hand calculation, Python, and a comparison with FrontISTR.

New to CAE? Start with the **[study plan](plan.md)**: one hour a day for 13 weeks, with one English sentence for each day.

!!! tip "Study English at the same time"
    Press the **🔊 Audio** button at the top right. Your browser reads the page aloud, one sentence at a time, and highlights the sentence. You can slow it down, or repeat one sentence. Press **日本語** at the top right to check the same section in Japanese.

!!! note "This is a first draft"
    If you find a mistake, please tell us in an [issue]({{REPO}}/issues). The labels inside the figures are in Japanese; a short word list follows each figure. Some chapters are only in Japanese for now.

{{章}}

Shapes and deformations in these pictures are exaggerated for explanation.

## Run the programs yourself

You do not need to install anything to read this book. The Python programs, the FrontISTR input files, and the instructions are on [GitHub]({{REPO}}).

The material values in the examples were chosen for explanation. Do not use them for design.
