# P vs NP, Indefinite-Law Conjecture (ILC), and Classical Barriers — Formal Proof Specification

**Author:** Seriki Yakub Walter (KUBU LEE)  
**Contact:** qubuhub@googlegroups.com  
**Ecosystem:** auraecosystem / web4hub / qubuhuborg

## 1. Core Complexity Classes & Witness Semantics

For finite alphabet $\Sigma = \{0,1\}$ and language $L \subseteq \Sigma^*$:

$$\mathbf{P} = \bigcup_{k \ge 1} \operatorname{DTIME}(n^k)$$

$$\mathbf{NP} = \left\{ L \subseteq \Sigma^* \;\middle|\; \exists V \in \mathbf{P},\; \exists k \in \mathbb{N} : \forall x \in \Sigma^*,\; x \in L \iff \exists w \in \Sigma^{\le |x|^k},\; V(x, w) = 1 \right\}$$

$$\mathbf{co\text{-}NP} = \left\{ L \subseteq \Sigma^* \;\middle|\; \overline{L} \in \mathbf{NP} \right\} = \left\{ L \subseteq \Sigma^* \;\middle|\; \exists V \in \mathbf{P},\; \exists k \in \mathbb{N} : \forall x \in \Sigma^*,\; x \in L \iff \forall w \in \Sigma^{\le |x|^k},\; V(x, w) = 1 \right\}$$

$$\mathbf{P} \subseteq \mathbf{NP} \cap \mathbf{co\text{-}NP} \subseteq \mathbf{NP} \cup \mathbf{co\text{-}NP} \subseteq \mathbf{PH} \subseteq \mathbf{PSPACE} \subseteq \mathbf{EXP}$$

---

## 2. Indefinite-Law Conjecture (ILC) Proof System Formulas

Let $\mathcal{D}$ be a propositional/first-order derivation calculus with verifier $\operatorname{Verify}_{\mathcal{D}}(x, \pi)$. The ILC proof obligations are:

1. **Soundness:**
   $$\forall x \in \Sigma^*,\; \forall \pi \in \Sigma^* : \left(\operatorname{Verify}_{\mathcal{D}}(x, \pi) = 1\right) \implies x \in L$$

2. **Completeness:**
   $$\forall x \in L,\; \exists \pi \in \Sigma^* : \operatorname{Verify}_{\mathcal{D}}(x, \pi) = 1$$

3. **Polynomial Boundedness (Proof Size & Verification Time):**
   $$\exists p, q \in \mathbb{N}[n] : \forall x \in L,\; \exists \pi : \operatorname{Verify}_{\mathcal{D}}(x, \pi) = 1 \;\land\; |\pi| \le p(|x|) \;\land\; T_{\operatorname{Verify}_{\mathcal{D}}}(x, \pi) \le q(|x|)$$

4. **Dual Refutation Parity ($\mathbf{NP} = \mathbf{co\text{-}NP}$ condition):**
   $$\left(\forall x \in \overline{L},\; \exists \pi^- : |\pi^-| \le p(|x|) \land \operatorname{Verify}_{\mathcal{D}^-}(x, \pi^-) = 1\right) \implies \overline{L} \in \mathbf{NP} \implies \mathbf{NP} = \mathbf{co\text{-}NP}$$

   If $\mathbf{NP} = \mathbf{co\text{-}NP}$, the Polynomial Hierarchy collapses to the first level:
   $$\mathbf{NP} = \mathbf{co\text{-}NP} \implies \forall k \ge 1,\; \Sigma_k^p = \Pi_k^p = \mathbf{NP} \implies \mathbf{PH} = \mathbf{NP}$$

5. **Constructive Search ($\mathbf{P} = \mathbf{NP}$ condition):**
   $$\exists S \in \mathbf{P} : \forall x \in L,\; \operatorname{Verify}_{\mathcal{D}}(x, S(x)) = 1 \implies \mathbf{P} = \mathbf{NP}$$

6. **Hidden-Oracle Exclusion (Rule-Schema Invariant):**
   For every inference rule $r = \frac{\Gamma_1, \dots, \Gamma_m}{\Delta}$ with side condition $\phi_r$:
   $$\phi_r \in \mathbf{P} \quad (\text{i.e., } T_{\phi_r}(|\Gamma_1| + \dots + |\Gamma_m| + |\Delta|) \le \operatorname{poly}(|x|))$$

---

## 3. Karp Reductions & Fuel-Bounded Verification

A polynomial-time many-one (**Karp**) reduction $A \le_p B$ is a function $f : \Sigma^* \to \Sigma^*$ computable in $\mathbf{P}$ such that:

$$\forall x \in \Sigma^* : x \in A \iff f(x) \in B$$

With explicit witness-lifting $g : \Sigma^* \to \Sigma^*$ and polynomial blowup bound $r \in \mathbb{N}[n]$:

$$V_A(x, w) = 1 \iff V_B(f(x), g(w)) = 1 \quad \land \quad |g(w)| \le r(|w|)$$

**Closure invariant:**
$$B \in \mathbf{P} \land A \le_p B \implies A \in \mathbf{P}$$

**Step-budget invariant in finite-domain harnesses (`ilc_audit`):**
$$\operatorname{Budget}(|w|) = c + |w|^d, \quad \operatorname{steps\_used}(x, w) \le \operatorname{Budget}(|w|)$$

If $\operatorname{steps\_used} > \operatorname{Budget}(|w|)$, execution terminates with `FuelExhaustedError` rather than asserting $x \notin L$.

---

## 4. Classical Barriers (Formal Statements)

| Barrier | Formal Statement | Consequence |
|---|---|---|
| **Relativization** (Baker–Gill–Solovay) | $\exists A, B \subseteq \Sigma^* : \mathbf{P}^A = \mathbf{NP}^A \;\land\; \mathbf{P}^B \neq \mathbf{NP}^B$ | Any proof invariant under oracle access ($\mathbf{P}^O$ vs $\mathbf{NP}^O$) cannot resolve $\mathbf{P}$ vs $\mathbf{NP}$. |
| **Natural Proofs** (Razborov–Rudich) | A combinatorial property $C_n$ of Boolean functions $f : \{0,1\}^n \to \{0,1\}$ is *natural* against $\mathcal{C}$ if: **(1) Constructivity:** $C_n \in \mathbf{P}$ in truth-table size $N = 2^n$; **(2) Largeness:** $\Pr_{f}[f \in C_n] \ge 2^{-O(n)}$; **(3) Usefulness:** $f \in C_n \implies f \notin \mathcal{C}$. | If strong one-way functions exist, no natural proof can separate $\mathbf{NP}$ from $\mathbf{P}/\text{poly}$. |
| **Algebrization** (Aaronson–Wigderson) | For every oracle $A$ and low-degree polynomial extension $\widetilde{A}$ over a finite field $\mathbb{F}$, standard arithmetized techniques hold relative to $(A, \widetilde{A})$. | Rules out proofs relying solely on arithmetization + diagonalization/simulation (e.g., $\mathbf{IP} = \mathbf{PSPACE}$ style) for separating $\mathbf{P}$ vs $\mathbf{NP}$. |

---

## 5. Barrier-Evading Lower-Bound Formulations

* **Algorithmic Method (Williams):**
  $$\exists \varepsilon > 0 : \text{CircuitSAT on } n\text{-var, } \operatorname{poly}(n)\text{-size circuits in } O(2^{n - n^\varepsilon}) \implies \mathbf{NEXP} \not\subseteq \mathbf{P}/\text{poly}$$
* **Proof Complexity (Cook–Reckhow):**
  $$\mathbf{NP} = \mathbf{co\text{-}NP} \iff \exists \text{ a polynomially bounded propositional proof system for } \mathrm{TAUT}$$
  Equivalently, proving super-polynomial proof-size lower bounds for *every* propositional proof system implies $\mathbf{NP} \neq \mathbf{co\text{-}NP}$ (and therefore $\mathbf{P} \neq \mathbf{NP}$).
