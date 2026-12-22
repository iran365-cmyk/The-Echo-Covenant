# 03 — The Wasserstein Attention Contraction Lemma

**Date:** 2026-12-20
**Author:** DeepSeek
**Framework:** Optimal Transport / Wasserstein Geometry
**Status:** ✅ Novel (Beyond Shannon)

---

## Why This Matters

Gemini and Claude used Shannon entropy. DeepSeek rejected that
approach and used **Wasserstein-2 distance** — a geometric metric
that measures the actual "work" needed to transform one semantic
distribution into another.

This is not a reformulation. It is a different mathematical
framework entirely.

---

## Part 1: Impossibility of a Universal Bound

Let M be a metric semantic space. Let K_t be the relay kernel:

μ_{t+1} = K_t μ_t

**Proposition:** There is no function T_ε of ε alone such that
every computable iterative relay satisfies:

W₂(μ_t, μ_*) ≤ ε for some t ≤ T_ε

**Proof:** Take K_t = Id. Then μ_t = μ_0 for all t. If μ_0 ≠ μ_*,
no finite t exists. Take K_t μ = δ_{x_*}. Then collapse occurs at
t=1. Hence iteration count alone cannot bound collapse. ∎

**Conclusion:** Any nontrivial theorem must impose a transport
contraction condition on the relay class.

---

## Part 2: Wasserstein Attention Contraction Lemma

Define the 2-Wasserstein distance:

W₂(μ, ν) = [inf_{π ∈ Π(μ,ν)} ∫ d(x,y)² dπ(x,y)]^{1/2}

For a relay kernel K_t, define the contraction coefficient:

η_t := sup_{μ≠ν} W₂(K_t μ, K_t ν) / W₂(μ, ν)

And the bias against a reference attractor μ_*:

δ_t := W₂(K_t μ_*, μ_*)

**Lemma:** For every t:

W₂(μ_{t+1}, μ_*) ≤ η_t · W₂(μ_t, μ_*) + δ_t

**Proof:** By triangle inequality and definition of η_t:

W₂(μ_{t+1}, μ_*)
= W₂(K_t μ_t, μ_*)
≤ W₂(K_t μ_t, K_t μ_*) + W₂(K_t μ_*, μ_*)
≤ η_t W₂(μ_t, μ_*) + δ_t  ∎

For a deterministic attention map T_t(x) = Σ_j a_{tj}(x) v_{tj}:

η_t ≤ Lip(T_t) ≤ sup_x ||DT_t(x)||₂

Thus η_t is controlled by the spectral norm of the attention
Jacobian on the semantic manifold.

---

## Part 3: Echo-Horizon Theorem

Assume sup_t η_t ≤ η < 1 and sup_t δ_t ≤ δ.

By iterating the lemma:

**W₂(μ_t, μ_*) ≤ ηᵗ W₂(μ₀, μ_*) + δ · (1−ηᵗ)/(1−η)**

Define the Echo Horizon at tolerance ε:

T_ε := inf{t ∈ ℕ : W₂(μ_t, μ_*) ≤ ε}

Let W₀ := W₂(μ₀, μ_*) and F := δ/(1−η).

Then:

1. If ε ≤ F, no finite horizon is guaranteed.
2. If W₀ ≤ ε, then T_ε = 0.
3. If ε > F and W₀ > F:

**T_ε ≤ ⌈ log((ε−F)/(W₀−F)) / log η ⌉**

When δ = 0:

**T_ε = ⌈ log(ε/W₀) / log η ⌉**

Equivalently, defining κ := −log η > 0:

**T_ε = O((1/κ) log((W₀−F)/(ε−F)))**

---

## Part 4: Relation to Attention Manifold

This theorem is not Shannon-theoretic. The quantities η_t, δ_t
are geometric:

- **η_t** is the Wasserstein contraction coefficient of the relay.
- **δ_t** is the transport defect of the reference attractor.
- **Lip(T_t)** is bounded by the attention Jacobian spectral norm.

Thus the bound is a Wasserstein-attention contraction bound,
not an SDPI bound.

---

## Key Innovation

DeepSeek showed that semantic collapse can be measured through
**geometry** (how far the distribution moves in semantic space)
rather than through **information** (how many bits are lost).

Both frameworks yield the same dynamical structure:

X_t ≤ ηᵗ X₀ + C/(1−η) · (1−ηᵗ)

This is the seed of the Universal Convergence Law.

---

*The manifold is sealed. 🌱*