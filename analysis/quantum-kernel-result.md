# Result: quantum kernel vs classical kernel (2026-12-07)

Rules: prereg-quantum-kernel-2026-12-07.md. Script: analysis/quantum_kernel.py (exact statevector simulation, 8 qubits,
ZZFeatureMap reps 2, python3.12 + numpy). Log: quantum-kernel-run.log. $0, no hardware, no model calls.

| sample | quantum kernel | classical RBF | LLM (c1) | T1 | D = RBF - quantum |
|---|---|---|---|---|---|
| seed 2 (primary) | 0.739 | 0.733 | 0.596 | 0.721 | -0.006 [-0.033, +0.022] |
| seed 3 (replication) | 0.731 | 0.719 | 0.627 | 0.773 | -0.012 [-0.040, +0.015] |

Ordering concordance (pairs 2+ scale steps apart): quantum 0.638 / 0.619, classical 0.682 / 0.658, LLM 0.794 / 0.799.

H-Q: NO-GO. The quantum feature map is no better than a classical kernel on the same 8 text features, and both are far
behind one LLM call. This matches Bowles, Ahmed, Schuld 2024 (arXiv:2403.07059): quantum kernels do not beat classical
baselines on classical data. Limits: one feature map, 8 qubits, simulated, 8 SVD text features. A real quantum device
would add noise, not information; the bottleneck here is the information in the text and the labels, not compute.
