# Structured Randomness Algorithm (SRA) Specification

**Version:** 1.0 (Napoleon)
**Implementation:** `src/sra_core.py`

## 1. Theoretical Foundation

The SRA bridges the gap between deterministic control (strict rules) and stochastic processes (randomness). It assumes that optimal network stability typically lies in a regime of "Structured Chaos"—where decisions follow a deterministic trend but possess sufficient entropy to prevent pattern prediction by adversaries.

## 2. Mathematical Definition

### 2.1 Core Update Rule

The state $s_{t+1}$ evolves according to:

$$
s_{t+1} = s_t + C_s R(s_t, t) + (1-C_s) N(s_t) + \epsilon(D_t)
$$

Where:

- $N(s_t)$: **Deterministic Component**. Weighted voting from AI servers.
- $R(s_t, t)$: **Stochastic Component**. Random selection from available valid decisions.
- $C_s$: **Structured Randomness Coefficient** $\in [0, 1]$.
- $\epsilon(D_t)$: **Temporal Perturbation**. Impact of execution delay $D_t$.

### 2.2 Adaptive Coefficient ($C_s$)

$C_s$ adapts dynamically based on network entropy (chaos level):

$$
C_s(t+1) = \alpha C_s(t) + (1-\alpha) g(\Delta E)
$$

- $\alpha$: Persistence factor (configured as `0.9`).
- $g(\Delta E)$: Sigmoid function mapping Entropy $\to$ Target $C_s$.
  - Low Entropy $\to$ Low $C_s$ (More Deterministic).
  - High Entropy $\to$ High $C_s$ (More Exploratory).

### 2.3 Temporal Delay ($D_t$)

Execution is never instantaneous. Delay is computed as:

$$
D_t \sim f(t, R) \approx \text{Uniform}(D_{min}, D_{max}) \times (1 + \gamma \cdot \text{Entropy})
$$

This prevents timing attacks by ensuring reaction times are non-constant.

### 2.4 Energy Conservation

The effective computational energy of the system is tracked as:

$$
E_{eff}(t) = F(s_t) + \int_{0}^{D_t} \phi(R, \tau) d\tau
$$

Implemented as:

```python
energy = entropy + (0.001 * delay_ms)
```

## 3. Implementation Logic

1.  **Input Vector**: Receive 3 decisions $[d_1, d_2, d_3]$ from AI servers.
2.  **Weight Generation**: Generate random weights $W = [w_1, w_2, w_3]$ such that $\sum W = 1$.
3.  **Deterministic Vote**: Calculate score for each decision type using weights $W$. Select majority $d_{det}$.
4.  **Stochastic Vote**: Randomly select one decision $d_{rand}$ uniformly.
5.  **Fusion**:
    - Generate random $r \sim U[0,1]$.
    - If $r < C_s$: Result is $d_{rand}$.
    - Else: Result is $d_{det}$.
6.  **Perturbation**: With probability $P_{pert}$ (10%), switch result to a valid alternative.
7.  **Delay Computation**: Calculate wait time $D_t$.

## 4. Stability Guarantees

Theorem 5.1 guarantees bounded evolution:

$$
\|s_{t+1} - s_t\| \leq L_1 \|R\| + L_2 D_t
$$

The system monitors this bound and reports a **Stability Score**. If the score drops below 0.8, the system is considered unstable and $C_s$ will naturally decrease to restore order.
