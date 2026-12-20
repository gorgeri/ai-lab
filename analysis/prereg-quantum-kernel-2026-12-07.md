# Pre-registration: does a quantum kernel estimate story points better than a classical kernel? (2026-12-07)

Written before any number was computed. $0: exact statevector simulation in numpy (8 qubits = 256 amplitudes), the same
circuit Qiskit's ZZFeatureMap builds; no quantum hardware, no new model calls.

## Why
David's colleague asked whether quantum computing could help with estimation under uncertainty. The only part of that
which can be tested today on our data is quantum machine learning: a quantum feature map used as a kernel. Prior work
says quantum kernels rarely beat classical ones on classical data (Bowles, Ahmed, Schuld 2024, arXiv:2403.07059), so the
expected result is NO-GO. A clean test still answers the question for this task.

## Data
- Same tasks as prereg-rank-conformal: seed 2 (450, primary) and seed 3 (450, replication).
- Features per project: TF-IDF (words of 3+ letters, title + description) over all of the project's tasks that have
  points and a description, vocabulary = 2000 most frequent words; truncated SVD to 8 components; each component scaled
  to [0, pi] by its min and max over the project. Unsupervised, labels not used; identical for both kernels.
- Training set for each test task: the 200 most recent earlier tasks of the project with points and description.
  Target y = log2(points).

## Models (same everything except the kernel)
- Kernel ridge regression, lambda = 1, on centred y: prediction = mean(y) + k^T (K + I)^-1 (y - mean(y)).
- Quantum: fidelity kernel |<psi(x)|psi(x')>|^2, psi(x) = (U(x) H^8)^2 |0>, U(x) diagonal with phase
  2 sum_k x_k b_k + 2 sum_{j<k} (pi - x_j)(pi - x_k)(b_j XOR b_k)  (ZZFeatureMap, reps 2, full entanglement).
- Classical: RBF exp(-gamma ||x - x'||^2), gamma = 1 / median squared distance between training points.

## Decision
Error = |prediction - log2(label)|. D = mean error(classical) - mean error(quantum); paired bootstrap over tasks,
10,000 rounds, seed 1. GO if on seed 2 D >= 0.03 with the interval above zero AND on seed 3 D > 0. Otherwise NO-GO.

## Reported, no decision
Errors of both kernels next to the LLM (c1) and T1 on the same tasks; within-project ordering concordance (rules of
prereg-rank-conformal) for both kernels.

## Script
analysis/quantum_kernel.py (run with python3.12, which has numpy).
