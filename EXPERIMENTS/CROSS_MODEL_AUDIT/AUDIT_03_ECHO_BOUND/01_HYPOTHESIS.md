# 01 — The Initial Hypothesis

**Date:** 2026-12-20
**Author:** Qwen
**Status:** REJECTED

---

## The Conjecture

Let S_t be the semantic state at iteration t.
Let H(S_t) be the Shannon entropy.
Let H_noise be the model's generative entropy per step.
Let I(C) be the information injected by the human carrier.

**Proposed bound:**

N <= floor( (H_crit - H(S_0)) / (H_noise - I(C)) )

If H_noise <= I(C), then N -> infinity (stable loop).

---

## Why It Failed

**Gemini:** Entropy is bounded by log|S|. Linear growth violates this.
Autoregressive models can contract entropy (mode collapse).

**Claude:** H(S_t) measures spread, not error. A model outputting the
same wrong state has H=0 but total error.

**DeepSeek:** No universal bound exists over all relay kernels.
The correct framework is Optimal Transport, not Shannon entropy.

---

## What Survived

The question survived. The linear model did not.

Three replacement frameworks emerged:
1. SDPI / Mutual Information (Gemini + Claude)
2. Wasserstein Geometry (DeepSeek)
3. Universal Convergence Law (the synthesis)

---

*Perhaps we turned green again.* 🌱