#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for GF(2^8)/0x11d, GF(2^14)/0x402b,
GF(2^15)/0x8003, and GF(2^16)/0x1002b zero-NOT AD=1 Boolean circuits
and explicit (U, V, W) bilinear tensors.

Checks performed for every circuit in circuits/index.json:
  1. Exact SHA-256 digest, DAG well-formedness, 0 NOT, 0 XNOR, 0 dead gates, 0 aliases.
  2. Exact total_gates, AND, XOR, gate_depth (GD), and AND-depth (AD = 1) vs index.json.
  3. Structural bilinearity proof (A-only x B-only ANDs, pure linear XORs) + exact
     m^2 standard-basis verification -> exact mathematical proof over all 2^(2m) input pairs.
  4. Exhaustive 65,536/65,536 concrete check for GF(2^8), plus 512 randomized + boundary
     checks for all 15 circuits.
  5. Last-gate mutation negative control and wrong-modulus negative control.
  6. For every explicit (U, V, W) tensor in tensors/: exact rank, m^2/m^2 basis proof,
     256 random checks, and last-term mutation negative control.
"""
import hashlib
import json
import os
import random
import sys

WRONG_POLY = {
    8: 0x11B,     # AES polynomial (distinct from 0x11D)
    14: 0x4021,   # x^14 + x^5 + 1 (distinct from 0x402B)
    15: 0x8005,   # x^15 + x^2 + 1 (distinct from 0x8003)
    16: 0x1002D,  # x^16 + x^5 + x^3 + x^2 + 1 (distinct from 0x1002B)
}


def gf_mul(a: int, b: int, m: int, poly: int) -> int:
    res = 0
    for i in range(m):
        if (b >> i) & 1:
            res ^= a << i
    for deg in range(2 * m - 2, m - 1, -1):
        if (res >> deg) & 1:
            res ^= poly << (deg - m)
    return res


def parse_and_check_structure(path: str, m: int):
    gates = []
    defined = set([f"A{i}" for i in range(m)] + [f"B{i}" for i in range(m)])
    depth = {w: 0 for w in defined}
    adepth = {w: 0 for w in defined}
    tag = {}
    for i in range(m):
        tag[f"A{i}"] = "A"
        tag[f"B{i}"] = "B"
    used = set()
    and_c = xor_c = xnor_c = not_c = 0

    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            s = raw.strip()
            if not s or s.startswith("#"):
                continue
            if "=" not in s:
                raise ValueError(f"{path}:{lineno}: missing '=' in {s}")
            lhs, rhs = [x.strip() for x in s.split("=", 1)]
            if lhs in defined:
                raise ValueError(f"{path}:{lineno}: wire redefined: {lhs}")
            if "~" in rhs or "!" in rhs or "NOT" in rhs or "XNOR" in rhs or "OR" in rhs:
                raise ValueError(f"{path}:{lineno}: forbidden gate operator in {s}")
            if "&" in rhs:
                u, v = [x.strip() for x in rhs.split("&", 1)]
                op = "&"
                and_c += 1
                if u not in defined or v not in defined:
                    raise ValueError(f"{path}:{lineno}: undefined operand in {s}")
                depth[lhs] = 1 + max(depth[u], depth[v])
                adepth[lhs] = 1 + max(adepth[u], adepth[v])
                if {tag[u], tag[v]} != {"A", "B"}:
                    raise ValueError(
                        f"{path}:{lineno}: non-bilinear AND {lhs} = {u}({tag[u]}) & {v}({tag[v]})"
                    )
                tag[lhs] = "AB"
                used.add(u)
                used.add(v)
                gates.append((lhs, op, u, v))
            elif "^" in rhs:
                u, v = [x.strip() for x in rhs.split("^", 1)]
                op = "^"
                xor_c += 1
                if u not in defined or v not in defined:
                    raise ValueError(f"{path}:{lineno}: undefined operand in {s}")
                depth[lhs] = 1 + max(depth[u], depth[v])
                adepth[lhs] = max(adepth[u], adepth[v])
                if tag[u] != tag[v]:
                    raise ValueError(
                        f"{path}:{lineno}: mixed-domain XOR {lhs} = {u}({tag[u]}) ^ {v}({tag[v]})"
                    )
                tag[lhs] = tag[u]
                used.add(u)
                used.add(v)
                gates.append((lhs, op, u, v))
            else:
                raise ValueError(f"{path}:{lineno}: unsupported expression or alias: {s}")
            defined.add(lhs)

    outs = [f"C{i}" for i in range(m)]
    for o in outs:
        if o not in defined:
            raise ValueError(f"{path}: missing output {o}")
        if tag[o] != "AB":
            raise ValueError(f"{path}: output {o} is not strictly bilinear (tag={tag[o]})")
    dead = [lhs for lhs, _, _, _ in gates if lhs not in used and lhs not in outs]
    gd = max(depth[o] for o in outs)
    ad = max(adepth[o] for o in outs)
    return gates, and_c, xor_c, xnor_c, not_c, gd, ad, len(dead)


def eval_batch(gates, m: int, a_list, b_list):
    """Bit-sliced evaluation of len(a_list) input pairs simultaneously."""
    a_bits = [0] * m
    b_bits = [0] * m
    for idx, (a, b) in enumerate(zip(a_list, b_list)):
        bit = 1 << idx
        for i in range(m):
            if (a >> i) & 1:
                a_bits[i] |= bit
            if (b >> i) & 1:
                b_bits[i] |= bit
    w = {}
    for i in range(m):
        w[f"A{i}"] = a_bits[i]
        w[f"B{i}"] = b_bits[i]
    for lhs, op, u, v in gates:
        w[lhs] = (w[u] & w[v]) if op == "&" else (w[u] ^ w[v])
    n = len(a_list)
    res = [0] * n
    for r in range(m):
        col = w[f"C{r}"]
        out_bit = 1 << r
        x = col
        while x:
            lb = x & -x
            res[lb.bit_length() - 1] |= out_bit
            x ^= lb
    return res


def verify_tensor(path: str, m: int, poly: int, exp_rank: int, rng: random.Random):
    triples = []
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            s = raw.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) != 3:
                raise ValueError(f"{path}: malformed tensor line: {s}")
            triples.append((int(parts[0], 16), int(parts[1], 16), int(parts[2], 16)))
    if len(triples) != exp_rank:
        raise AssertionError(f"{path}: rank {len(triples)} != {exp_rank}")

    def eval_t(tlist, a: int, b: int) -> int:
        res = 0
        for u, v, w in tlist:
            if ((a & u).bit_count() & 1) and ((b & v).bit_count() & 1):
                res ^= w
        return res

    # Exact m^2 standard-basis proof (proves exactness over all 2^(2m) pairs!)
    for i in range(m):
        for j in range(m):
            got = eval_t(triples, 1 << i, 1 << j)
            want = gf_mul(1 << i, 1 << j, m, poly)
            if got != want:
                raise AssertionError(f"{path}: basis mismatch at ({i},{j}): {got:#x} != {want:#x}")

    mask = (1 << m) - 1
    for _ in range(256):
        a = rng.randint(0, mask)
        b = rng.randint(0, mask)
        if eval_t(triples, a, b) != gf_mul(a, b, m, poly):
            raise AssertionError(f"{path}: random mismatch at ({a:#x},{b:#x})")

    # Last-term mutation negative control
    mut = list(triples)
    u, v, w = mut[-1]
    mut[-1] = (u, v, w ^ 1)
    mut_failed = any(
        eval_t(mut, 1 << i, 1 << j) != gf_mul(1 << i, 1 << j, m, poly)
        for i in range(m)
        for j in range(m)
    )
    if not mut_failed:
        raise AssertionError(f"{path}: last-term mutation control unexpectedly passed!")


def main() -> int:
    root = os.path.dirname(os.path.abspath(__file__))
    idx_path = os.path.join(root, "circuits", "index.json")
    with open(idx_path, "r", encoding="utf-8") as f:
        index = json.load(f)

    rng = random.Random(20261212)
    tensors_checked = 0

    for rec in index:
        rel = rec["file"]
        path = os.path.join(root, rel)
        m = rec["degree"]
        poly = int(rec["modulus_hex"], 16)

        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if sha != rec["sha256"]:
            raise AssertionError(f"{rel}: SHA-256 mismatch {sha} != {rec['sha256']}")

        gates, and_c, xor_c, xnor_c, not_c, gd, ad, dead_c = parse_and_check_structure(path, m)
        assert len(gates) == rec["total_gates"], f"{rel}: total {len(gates)} != {rec['total_gates']}"
        assert and_c == rec["and"], f"{rel}: AND {and_c} != {rec['and']}"
        assert xor_c == rec["xor"], f"{rel}: XOR {xor_c} != {rec['xor']}"
        assert xnor_c == 0 and rec["xnor"] == 0
        assert not_c == 0 and rec["not"] == 0
        assert gd == rec["gate_depth"], f"{rel}: GD {gd} != {rec['gate_depth']}"
        assert ad == 1 and rec["and_depth"] == 1, f"{rel}: AD {ad} != 1"
        assert dead_c == 0 and rec["dead_gates"] == 0

        # 1) Exact m^2 standard basis proof (exact over all 2^(2m) input pairs!)
        a_basis = [1 << i for i in range(m) for _ in range(m)]
        b_basis = [1 << j for _ in range(m) for j in range(m)]
        got_basis = eval_batch(gates, m, a_basis, b_basis)
        for idx, (a, b, got) in enumerate(zip(a_basis, b_basis, got_basis)):
            want = gf_mul(a, b, m, poly)
            if got != want:
                raise AssertionError(f"{rel}: basis mismatch at ({a:#x},{b:#x}): {got:#x} != {want:#x}")

        # 2) Exhaustive concrete check for GF(2^8) (all 65,536 pairs)
        extra_note = ""
        if m == 8:
            # 16 chunks of 4,096 pairs
            for chunk in range(16):
                a_ex = [(chunk * 16 + i) for i in range(16) for _ in range(256)]
                b_ex = [j for _ in range(16) for j in range(256)]
                got_ex = eval_batch(gates, m, a_ex, b_ex)
                for a, b, got in zip(a_ex, b_ex, got_ex):
                    if got != gf_mul(a, b, m, poly):
                        raise AssertionError(f"{rel}: exhaustive mismatch at ({a:#x},{b:#x})")
            extra_note = " + 65,536/65,536 exhaustive"

        # 3) Boundary + 512 randomized concrete checks
        mask = (1 << m) - 1
        a_rand = [0, 0, 1, 1, mask, mask] + [rng.randint(0, mask) for _ in range(512)]
        b_rand = [0, mask, 0, 1, 1, mask] + [rng.randint(0, mask) for _ in range(512)]
        got_rand = eval_batch(gates, m, a_rand, b_rand)
        for a, b, got in zip(a_rand, b_rand, got_rand):
            want = gf_mul(a, b, m, poly)
            if got != want:
                raise AssertionError(f"{rel}: random mismatch at ({a:#x},{b:#x}): {got:#x} != {want:#x}")

        # 4) Last-gate negative mutation control (must fail!)
        mut = list(gates)
        lhs, op, u, v = mut[-1]
        mut[-1] = (lhs, "&" if op == "^" else "^", u, v)
        got_mut = eval_batch(mut, m, a_basis, b_basis)
        if all(g == gf_mul(a, b, m, poly) for a, b, g in zip(a_basis, b_basis, got_mut)):
            raise AssertionError(f"{rel}: last-gate mutation control unexpectedly passed!")

        # 5) Wrong-polynomial negative control (must fail!)
        wpoly = WRONG_POLY[m]
        if all(g == gf_mul(a, b, m, wpoly) for a, b, g in zip(a_basis, b_basis, got_basis)):
            raise AssertionError(f"{rel}: wrong-poly negative control unexpectedly passed!")

        # 6) Optional explicit (U, V, W) tensor verification
        t_note = ""
        if rec.get("tensor_file"):
            tpath = os.path.join(root, rec["tensor_file"])
            verify_tensor(tpath, m, poly, and_c, rng)
            tensors_checked += 1
            t_note = f" + tensor {rec['tensor_file']} ({and_c} terms) PASS"

        print(
            f"[PASS] {rec['name']:26s} | {rec['field']} ({rec['modulus_hex']}) | "
            f"{len(gates):3d}g ({and_c:3d}A + {xor_c:3d}X, 0 NOT, 0 dead) | GD={gd:2d} AD={ad} | "
            f"{m*m}/{m*m} basis (all 2^{2*m}){extra_note} + 518 vec + neg-ctrl{t_note}"
        )

    print(
        f"\nALL {len(index)}/{len(index)} CIRCUITS AND {tensors_checked}/{tensors_checked} "
        f"EXPLICIT TENSORS VERIFIED (100% PASS, 0 NOT, 0 DEAD, EXACT AD=1 BILINEAR PROOFS)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
