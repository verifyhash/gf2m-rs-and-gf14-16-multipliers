# Verified Zero-NOT `AD = 1` Polynomial-Basis Boolean Circuits for `GF(2^8)` Reed–Solomon (`0x11d`), `GF(2^14)` (`0x402b`), `GF(2^15)` (`0x8003`), and `GF(2^16)` (`0x1002b`)

Fifteen machine-verified, zero-NOT, zero-XNOR, zero-dead-gate straight-line Boolean circuits over `{AND, XOR}` at strict multiplicative depth `AD = 1` — paired with three plain-text explicit `(U, V, W)` minimum-AND bilinear factorizations (`tensors/*.txt`) — implementing polynomial-basis multiplication across four widely used binary extension fields not covered by NIST `usnistgov/Circuits` (`data/slp/gf/`) or `Swapnil-jain/gf2m-circuits`:

- **`GF(2^8)` Reed–Solomon / QR / RAID-6 / CCSDS** (`x^8 + x^4 + x^3 + x^2 + 1`, `0x11d`)
- **`GF(2^14)` BCH / NAND Flash ECC** (`x^14 + x^5 + x^3 + x + 1`, `0x402b`)
- **`GF(2^15)` Trinomial BCH** (`x^15 + x + 1`, `0x8003`)
- **`GF(2^16)` 16-Bit Coding / Composite S-Boxes** (`x^16 + x^5 + x^3 + x + 1`, `0x1002b`)

All circuits are proven exact across **all $2^{2m}$ input pairs** ($2^{16}$, $2^{28}$, $2^{30}$, and $2^{32}$) via structural bilinearity verification combined with exact $m^2 / m^2$ standard-basis checks (plus exhaustive `65,536 / 65,536` concrete evaluation for `GF(2^8)`).

## Headline Results (`AD = 1`, `0` NOT, `0` XNOR, `0` Dead Gates)

- **`GF(2^8) / 0x11d` (Reed–Solomon):**
  - **Min-Gate:** **`107` gates** (`36` AND + `71` XOR, `GD = 11`, `AD = 1`) — **`-21` gates** below Bernstein `M(8) + naive_reduction(0x11d)` (`100 + 28 = 128` gates) and matching the `107`-gate total achieved for the AES field `GF(2^8)/0x11b` in `Swapnil-jain/gf2m-circuits` (`aes107_d13`).
  - **Low-Depth Frontier:** **`108` gates at `GD = 8`** (`36` AND + `72` XOR) and **`115` gates at `GD = 6`** (`36` AND + `79` XOR).
  - **Min-AND (`AD = 1`):** **`24` AND gates** (`117` total, `GD = 15`, explicit tensor `tensors/gf256_0x11d_r24.txt`), constructed via $\mathbb{P}^1 / \mathbb{F}_4$ interpolation (`5` degree-1 places $\times 3$ + `1` degree-2 place $\times 9 = 24$ ANDs), matching the exact bilinear multiplicative complexity $\mu_2(8) = 24$ (`2.67x` fewer ANDs than `64`-AND Mastrovito).
- **`GF(2^14) / 0x402b` (BCH / NAND Flash ECC):**
  - **Min-Gate:** **`314` gates** (`112` AND + `202` XOR, `GD = 11`, `AD = 1`) — **`-27` gates** below Bernstein `M(14) + naive_reduction(0x402b)` (`289 + 52 = 341` gates).
  - **Low-Depth Frontier:** **`332` gates at `GD = 9`** (`-9` gates vs. `341`) and **`345` gates at `GD = 8`**.
  - **Min-AND (`AD = 1`):** **`51` AND gates** (`328` total, `GD = 23`, explicit tensor `tensors/gf16384_0x402b_r51.txt`), constructed via $\mathbb{P}^1 / \mathbb{F}_4$ interpolation (`5` degree-1 places $\times 3$ + `4` degree-2 places $\times 9 = 51$ ANDs), matching the published symmetric bilinear bound $\mu_2^{\mathrm{sym}}(14) \le 51$ (`3.84x` fewer ANDs than `196`-AND Mastrovito while still **`-13` total gates** below `M(14) + naive_reduction`).
- **`GF(2^15) / 0x8003` (Trinomial BCH):**
  - **Min-Gate:** **`327` gates** (`117` AND + `210` XOR, `GD = 9`, `AD = 1`) — **`-13` gates** below NIST `Bin-poly-mult-15 + naive_reduction(0x8003)` (`312 + 28 = 340` gates, Find & Peralta, *IEEE TC* 2019) at the same `GD = 9` as the unreduced NIST multiplier, and **`-30` gates** below Bernstein `M(15) + naive_reduction` (`329 + 28 = 357` gates).
  - **Low-Depth Frontier:** **`339` gates at `GD = 8`** (`-1` gate and shallower than unreduced NIST `Bin-poly-mult-15`'s `GD = 9`) and **`357` gates at `GD = 7`**.
  - **Min-AND (`AD = 1`):** **`54` AND gates** (`371` total, `GD = 23`, explicit tensor `tensors/gf32768_0x8003_r54.txt`), constructed via $\mathbb{P}^1 / \mathbb{F}_8$ interpolation (`9` $\mathbb{F}_8$-rational points $\times 6 = 54$ ANDs), matching the published symmetric bilinear bound $\mu_2^{\mathrm{sym}}(15) \le 54$ (`4.17x` fewer ANDs than `225`-AND Mastrovito).
- **`GF(2^16) / 0x1002b` (16-Bit Coding / Composite S-Boxes):**
  - **Min-Gate:** **`366` gates** (`108` AND + `258` XOR, `GD = 16`, `AD = 1`) — **`-43` gates** below NIST `Bin-poly-mult-16 + naive_reduction(0x1002b)` (`349 + 60 = 409` gates), **`-44` gates** below Bernstein `M(16) + naive_reduction` (`350 + 60 = 410` gates), and **`-132` gates** below our Min-AND (`60` AND) `GF(2^16)/0x1002b` circuit in `verifyhash/ag-hermitian-gf2n-boolean-circuits` (`498` gates @ `GD = 15`, `doi:10.5281/zenodo.25113543`). For cross-basis context, Boyar, Find & Peralta (*Cryptography and Communications*, 2019) report a `381`-gate, `GD = 8` multiplier for `GF(2^16)` in a normal-basis tower field `GF((((2^2)^2)^2)^2)`; our standard polynomial-basis `GF(2^16)/0x1002b` frontier achieves **`366` gates** (`-15` gates total at `GD = 16`), **`382` gates at `GD = 10`**, and **`427` gates at `GD = 8`**.

## Complete Circuit Table (Generated Directly from `circuits/index.json`)

Every circuit uses strictly 2-input `AND` (`&`) and `XOR` (`^`) gates (`0` NOT, `0` XNOR, `0` dead gates, `0` wire aliases, `AD = 1`):

| Circuit | Field (Modulus) | Mode | Total Gates | AND | XOR | GD | AD | Explicit Tensor | Construction | Exact Proof |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| `gf256_0x11d_min_gate` | **GF(2^8)** (`0x11d`) | `min_gate` | **107** | 36 | 71 | **11** | 1 | — | `Block(K4 x SB2)` + Transposed-RNBP | All $2^{16}$ (basis + exhaustive) |
| `gf256_0x11d_d8` | **GF(2^8)** (`0x11d`) | `balanced_d8` | **108** | 36 | 72 | **8** | 1 | — | `Block(K4 x SB2)` + Fanout-Capped TBP | All $2^{16}$ (basis + exhaustive) |
| `gf256_0x11d_min_gd` | **GF(2^8)** (`0x11d`) | `min_gd` | **115** | 36 | 79 | **6** | 1 | — | `Block(K4 x SB2)` + Kraft-DCLO | All $2^{16}$ (basis + exhaustive) |
| `gf256_0x11d_min_and` | **GF(2^8)** (`0x11d`) | `min_and` | **117** | 24 | 93 | **15** | 1 | `tensors/gf256_0x11d_r24.txt` | $\mathbb{P}^1/\mathbb{F}_4$ (`5x3+1x9`) + TBP | All $2^{16}$ (basis + exhaustive) |
| `gf16384_0x402b_min_gate` | **GF(2^14)** (`0x402b`) | `min_gate` | **314** | 112 | 202 | **11** | 1 | — | `Trunc1(Block(Mont5 x SB3))` + TBP | All $2^{28}$ (`196/196` basis) |
| `gf16384_0x402b_d9` | **GF(2^14)** (`0x402b`) | `balanced_d9` | **332** | 112 | 220 | **9** | 1 | — | `Trunc1(Block(Mont5 x SB3))` + Kraft-DCLO | All $2^{28}$ (`196/196` basis) |
| `gf16384_0x402b_min_gd` | **GF(2^14)** (`0x402b`) | `min_gd` | **345** | 121 | 224 | **8** | 1 | — | `Trunc2(Stride(K4 x SB4))` + Kraft-DCLO | All $2^{28}$ (`196/196` basis) |
| `gf16384_0x402b_min_and` | **GF(2^14)** (`0x402b`) | `min_and` | **328** | 51 | 277 | **23** | 1 | `tensors/gf16384_0x402b_r51.txt` | $\mathbb{P}^1/\mathbb{F}_4$ (`5x3+4x9`) + TBP | All $2^{28}$ (`196/196` basis) |
| `gf32768_0x8003_min_gate` | **GF(2^15)** (`0x8003`) | `min_gate` | **327** | 117 | 210 | **9** | 1 | — | `Stride(Mont5 x SB3)` + Shuffled TBP | All $2^{30}$ (`225/225` basis) |
| `gf32768_0x8003_d8` | **GF(2^15)** (`0x8003`) | `balanced_d8` | **339** | 117 | 222 | **8** | 1 | — | `Stride(Mont5 x SB3)` + Kraft-DCLO | All $2^{30}$ (`225/225` basis) |
| `gf32768_0x8003_min_gd` | **GF(2^15)** (`0x8003`) | `min_gd` | **357** | 150 | 207 | **7** | 1 | — | `Stride(K3 x SB5)` + Kraft-DCLO | All $2^{30}$ (`225/225` basis) |
| `gf32768_0x8003_min_and` | **GF(2^15)** (`0x8003`) | `min_and` | **371** | 54 | 317 | **23** | 1 | `tensors/gf32768_0x8003_r54.txt` | $\mathbb{P}^1/\mathbb{F}_8$ (`9x6`) + TBP | All $2^{30}$ (`225/225` basis) |
| `gf65536_0x1002b_min_gate` | **GF(2^16)** (`0x1002b`) | `min_gate` | **366** | 108 | 258 | **16** | 1 | — | `Block(K8 x SB2)` + Shuffled TBP | All $2^{32}$ (`256/256` basis) |
| `gf65536_0x1002b_d10` | **GF(2^16)** (`0x1002b`) | `balanced_d10` | **382** | 144 | 238 | **10** | 1 | — | `Block(K4 x SB4)` + Shuffled TBP | All $2^{32}$ (`256/256` basis) |
| `gf65536_0x1002b_min_gd` | **GF(2^16)** (`0x1002b`) | `min_gd` | **427** | 144 | 283 | **8** | 1 | — | `Block(K4 x SB4)` + Kraft-DCLO | All $2^{32}$ (`256/256` basis) |

## Comparison Against Published Baselines

Only directly verified primary-source baselines are listed below. For polynomial-basis fields without dedicated prior published circuits, the standard comparison baseline follows `Swapnil-jain/gf2m-circuits` (`tools/naive_reduction.py`): combining the smallest published unreduced binary polynomial multiplier $M(m)$ with cascade modular reduction (`naive_reduction(P)` XORs).

| Field (Polynomial) | Published Baseline (Primary Source) | Baseline Gates / ANDs | Our Min-Gate (`AD = 1`) | Our Low-Depth (`AD = 1`) | Our Min-AND (`AD = 1`) |
| --- | --- | --- | --- | --- | --- |
| **`GF(2^8)`** (`0x11d`) | Bernstein `M(8)=100` (`binary.cr.yp.to/m.html`, 2000) + `naive_reduction(0x11d)=28` | `128g` (Mastrovito: `64` ANDs) | **`107g`** (`36A`, `GD=11`, **`-21g`**) | **`108g @ GD=8`**, **`115g @ GD=6`** | **`24A`** (`117g`, matches $\mu_2(8)=24$) |
| **`GF(2^14)`** (`0x402b`) | Bernstein `M(14)=289` (`binary.cr.yp.to/m.html`, 2000) + `naive_reduction(0x402b)=52` | `341g` (Mastrovito: `196` ANDs) | **`314g`** (`112A`, `GD=11`, **`-27g`**) | **`332g @ GD=9`**, **`345g @ GD=8`** | **`51A`** (`328g`, matches $\mu_2^{\mathrm{sym}}(14)\le 51$) |
| **`GF(2^15)`** (`0x8003`) | NIST `Bin-poly-mult-15` (`312g`, `117A`, `GD=9`, Find–Peralta 2019) + `naive_reduction(0x8003)=28`; Bernstein `M(15)+28 = 357` | `340g` (`357g` Bernstein; Mastrovito: `225` ANDs) | **`327g`** (`117A`, `GD=9`, **`-13g`**) | **`339g @ GD=8`**, **`357g @ GD=7`** | **`54A`** (`371g`, matches $\mu_2^{\mathrm{sym}}(15)\le 54$) |
| **`GF(2^16)`** (`0x1002b`) | NIST `Bin-poly-mult-16` (`349g`, `144A`, `GD=8`, Find–Peralta 2019) + `naive_reduction(0x1002b)=60`; Boyar–Find–Peralta (2019) normal tower basis: `381g @ GD=8`; VerifyHash `089` (`doi:10.5281/zenodo.25113543`): `60A / 498g @ GD=15` | `409g` poly-basis (`381g @ GD=8` tower; `498g / 60A` AG-CRT; Mastrovito: `256` ANDs) | **`366g`** (`108A`, `GD=16`, **`-43g`** vs. NIST+naive, `-15g` vs. tower `381g`) | **`382g @ GD=10`**, **`427g @ GD=8`** | See `doi:10.5281/zenodo.25113543` (`60A`) |

> **Scope note:** No claim of unrestricted global gate-count or depth optimality is made. The normal-basis tower multiplier of Boyar, Find & Peralta (2019) (`381` gates at `GD = 8`) operates in a different field representation (`GF((((2^2)^2)^2)^2)`) and achieves lower depth than our `366`-gate polynomial-basis circuit (`GD = 16`), whereas our polynomial-basis `GF(2^16)/0x1002b` circuit achieves fewer total gates (`366` vs. `381`) directly in the standard polynomial basis without basis-conversion matrices.

## Algebraic Constructions

1. **Factored Linear Reduction (`Out x SB(n_in)`):**
   Every `AD = 1` bilinear multiplier has the form $C = W \cdot ((U \cdot A) \odot (V \cdot B)) \pmod 2$ over $\mathbb{F}_2$. When an outer subquadratic multiplier (`K4`, `Mont5`, `K3`, `K8`, optionally truncated or strided by $x \mapsto x^s$) is tensored with an inner schoolbook block `SB(n_in)`, the inner diagonal sums $W_{\mathrm{in}}$ are disjoint blocks of exact cost $R_{\mathrm{in}} - (2 n_{\mathrm{in}} - 1)$ XORs at depth $\lceil \log_2 n_{\mathrm{in}} \rceil \le 2$. Folding the modular reduction matrix $M_p$ into the outer recombination matrix yields $W = W_{\mathrm{outer}} \cdot (I_{R_{\mathrm{out}}} \otimes W_{\mathrm{in}})$, compressing the global linear synthesis target width by $2\times$–$3\times$ and allowing algebraic cancellations between Karatsuba/Montgomery recombination and modular reduction mod $p(x)$.
2. **Exact Transposition Principle & Fanout-Capped RNBP:**
   Synthesizing the transpose $W_{\mathrm{outer}}^T$ ($N_{\mathrm{diag}} \times m$, with only $m \in \{8, 14, 15, 16\}$ input columns) via randomized norm-based Boyar–Peralta (RNBP) and reversing the linear DAG via arrival-aware Huffman fan-out trees yields exact XOR count $\#\mathrm{XOR}(W_{\mathrm{outer}}) = \#\mathrm{XOR}(W_{\mathrm{outer}}^T) + N_{\mathrm{diag}} - m$. Bounding internal fan-out in $W_{\mathrm{outer}}^T$ trades a small number of XOR gates for sharp gate-depth reductions (e.g., `GF(2^8)/0x11d` drops from `107g @ GD=11` to `108g @ GD=8`; `GF(2^15)/0x8003` hits `327g @ GD=9`).
3. **Exact Kraft-Guarded Depth-Constrained Linear Optimization (DCLO):**
   For shallow-depth targets (`GD = 6..9`), each row $r$ with active arrival depths $\{d(w) : w \in S_r\}$ can finish at depth $\le D$ iff $\sum_{w \in S_r} 2^{d(w)} \le 2^D$. Candidate XOR merges $g = u \oplus v$ are substituted only into rows whose Kraft sum stays $\le 2^D$, guaranteeing exact target depth while maximizing common subexpression sharing.
4. **Projective-Line $\mathbb{P}^1(\mathbb{F}_q)$ Interpolation (`Min-AND`):**
   Explicit $\mathbb{F}_2$-linear field isomorphisms $T \in \mathrm{GL}_m(\mathbb{F}_2)$ map `GF(2^8)/0x11d` $\cong \mathbb{F}_4[Y]/(P_4)$, `GF(2^14)/0x402b` $\cong \mathbb{F}_4[Y]/(P_7)$, and `GF(2^15)/0x8003` $\cong \mathbb{F}_8[Y]/(P_5)$. Evaluating and interpolating on $\mathbb{P}^1(\mathbb{F}_4)$ (`5` degree-1 + `1` or `4` degree-2 places) and $\mathbb{P}^1(\mathbb{F}_8)$ (`9` degree-1 places), then conjugating $U_{\mathrm{std}} = U_t T$, $W_{\mathrm{std}} = T^{-1} W_t$, realizes the exact bilinear ranks **`24`** (`GF(2^8)`), **`51`** (`GF(2^14)`), and **`54`** (`GF(2^15)`) at `AD = 1`.

## Plain-Text `(U, V, W)` Tensor Format (5-Line Verification)

Each file in `tensors/` lists $R$ rank-1 bilinear triples `u_k v_k w_k` in LSB-first hex satisfying $a \cdot b = \bigoplus_{k=1}^R (\langle u_k, a \rangle_2 \land \langle v_k, b \rangle_2) \cdot w_k$:

```python
triples = [tuple(int(x, 16) for x in ln.split()) for ln in open("tensors/gf16384_0x402b_r51.txt") if not ln.startswith("#")]
def mul_gf14(a, b):
    r = 0
    for u, v, w in triples:
        if ((a & u).bit_count() & 1) and ((b & v).bit_count() & 1): r ^= w
    return r
```

## Independent Verification

```bash
python3 verify_gf2m_multipliers.py
sha256sum -c SHA256SUMS
```

`verify_gf2m_multipliers.py` has zero external dependencies and proves exactness of every `.slp` circuit across all $2^{2m}$ input pairs via structural bilinearity checking (`A`-only $\times$ `B`-only ANDs, `AD = 1`, `0` NOT, `0` XNOR, `0` dead gates) plus exact $m^2 / m^2$ standard-basis evaluation, exhaustive `65,536/65,536` concrete checks on `GF(2^8)`, `518` boundary + randomized checks per circuit, last-gate and wrong-polynomial negative controls, and full verification of all three explicit `(U, V, W)` tensors.

## References

- D. J. Bernstein, *Optimizing linear maps mod 2* & *Binary polynomial multiplication tables (`M(n)`)*, `https://binary.cr.yp.to/m.html`, 2000–2009.
- A. Reyhani-Masoleh and M. A. Hasan, *Low complexity bit parallel architectures for polynomial basis multiplication over $\mathrm{GF}(2^m)$*, IEEE Trans. Computers 53(8):945–955, 2004.
- P. L. Montgomery, *Five, Six, and Seven-Term Karatsuba-Like Formulae*, IEEE Trans. Computers 54(3):362–369, 2005.
- J. Boyar and R. Peralta, *A New Combinational Logic Minimization Technique with Applications to Cryptology*, SEA 2010, LNCS 6049:178–189.
- M. Cenk and F. Özbudak, *On multiplication in finite fields*, Journal of Complexity 26(2):172–186, 2010.
- M. G. Find and R. Peralta, *Better Circuits for Binary Polynomial Multiplication*, IEEE Trans. Computers 68(4):624–630, 2019 (`doi:10.1109/TC.2018.2874662`; `https://github.com/usnistgov/Circuits`).
- J. Boyar, M. G. Find, and R. Peralta, *Small Low-Depth Circuits for Cryptographic Applications*, Cryptography and Communications 11(1):109–127, 2019.
- S. Ballet, J. Chaumine, J. Pieltant, M. Rambaud, H. Randriambololona, and R. Rolland, *On the tensor rank of multiplication in finite extensions of finite fields and related issues in algebraic geometry*, Russian Math. Surveys 76(1):29–89, 2021 (`arXiv:1906.07456`, Table 2).
- S. Jain, *gf2m-circuits*, `https://github.com/Swapnil-jain/gf2m-circuits`, 2026.
- VerifyHash, *`verifyhash/gf2m-multipliers`* (`doi:10.5281/zenodo.25080639`, `doi:10.5281/zenodo.25083639`) and *`verifyhash/ag-hermitian-gf2n-boolean-circuits`* (`doi:10.5281/zenodo.25113543`), 2026.

## License

MIT License — Copyright (c) 2026 VerifyHash (`https://verifyhash.com`).
