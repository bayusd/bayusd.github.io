#!/usr/bin/env python3
"""Independent checks for arXiv:2612.13694 on-spend estimates (AIBTC mxg8zr1ca613934ac504).
Every number in the Lead/gist traces to this script's output (onsend-check.json).
Run: python3 onsend_check.py  (reads census-975019.json, mempool-sample.json if present)
"""
import json, math, os, datetime

R = {}
def rec(k, v): R[k] = v; print(f"{k}: {v}")

# ---------- (a) WPA / fleet arithmetic (paper Sec I B, Table II) ----------
m, w = 256, 16
C_PA = 1.20e6                      # Haner et al. point addition, Toffoli (Sec I B)
C_WPA = 3 * 2**w + C_PA            # 3 QROM lookups + PA (Sec I A 1)
t_tof = 15e-6                      # 10 us reaction + 50% overhead (Sec I B, Table I caption)
t_wpa = C_WPA * t_tof
rec("C_WPA_toffoli", C_WPA)
rec("t_wpa_s", round(t_wpa, 4))

# cloned priming: Delta_l=48 -> l=208, n=ceil(208/16)=13; pre=ceil(269/16)=17; 11 cloning PAs
l_clone = m - 48
n_clone = math.ceil(l_clone / w)
pre_clone = math.ceil((m + 13) / w)
rec("cloned_n", n_clone); rec("cloned_prekey_wpas", pre_clone)
rec("cloned_fleet_wpa_equiv", pre_clone + n_clone + 11)   # 17+13+11=41 (bare PA <= WPA)
rec("cloned_alt_Delta0_n", math.ceil(m / w))              # 16 machines if Delta_l=0, zeta=0

# independent priming: s=16, l=16; Qunundrum estimate 33, simulation 36, paper picks 37;
# Sec II C sine top-window preliminary estimate: n=19 (AI-assisted, not yet trusted by authors)
for n in (37, 36, 33, 19):
    rec(f"indep_n{n}_fleet_wpas", n * (pre_clone - 1 + 1))  # 16 pre (initial lookup) + 1 post
rec("indep_lattice_dim_n37", 38); rec("indep_lattice_dim_n19", 20)

# single-machine baselines: Table I prior = 14 WPA (Babbush Delta_l=32); Table II single = 13 WPA (Delta_l=48)
for k in (14, 13):
    rec(f"single_{k}wpa_t_s", round(k * t_wpa, 2))

# ---------- (b) P = exp(-t/T) reproduction + extensions ----------
def P(t, T=600.0): return math.exp(-t / T)
table1 = {  # (T, paper prior %, paper this-work %)
    "BTC": (600, 61.4, 96.6), "BCH": (600, 61.4, 96.6), "LTC": (150, 14.2, 87.0),
    "ZEC": (75, 2.0, 75.7), "DOGE": (60, 0.8, 70.6)}
for name, (T, pp, pw) in table1.items():
    rec(f"table1_{name}_prior_recomputed_pct", round(100 * P(14 * t_wpa, T), 2))
    rec(f"table1_{name}_prior_paper_pct", pp)
    rec(f"table1_{name}_this_recomputed_pct", round(100 * P(t_wpa, T), 2))
    rec(f"table1_{name}_this_paper_pct", pw)
rec("table1_ETH_poisson_pct", round(100 * P(t_wpa, 12), 2))   # paper prints 9.8% (empirical, different model)
rec("P_single_Delta48_pct", round(100 * P(13 * t_wpa), 2))    # 63.5% - paper's own single-machine row
rec("P_slowclock_2100s_pct", round(100 * P(2100), 2))         # paper Sec I C 1: >3%

# recovery-time sweep (BTC)
for t in (5, 10.48, 20.95, 26, 41.9, 62.85, 83.8, 104.75, 132, 272.3, 292.6, 525, 600, 1200, 2100):
    rec(f"P_t{t}s_pct", round(100 * P(t), 2))
# reaction-time sweep: t = C_WPA * reaction * 1.5
for r_us in (5, 10, 20, 30, 63, 100):
    t = C_WPA * r_us * 1e-6 * 1.5
    rec(f"reaction_{r_us}us_t_s", round(t, 2)); rec(f"reaction_{r_us}us_P_pct", round(100 * P(t), 2))
# CPA sweep (circuit progress): t proportional to (3*2^w + CPA)
for cpa in (0.6e6, 0.9e6, 1.2e6, 1.8e6):
    t = (3 * 2**w + cpa) * t_tof
    rec(f"CPA_{cpa:.1e}_t_s", round(t, 2)); rec(f"CPA_{cpa:.1e}_P_pct", round(100 * P(t), 2))
# post-processing + propagation add-ons
for extra in (0.5, 1, 2, 5, 10):
    rec(f"P_t_plus_{extra}s_pct", round(100 * P(t_wpa + extra), 2))
# template-lag delta: block found in (t, t+delta) still includes victim (already in template)
for d in (1, 2, 5):
    rec(f"P_template_lag_{d}s_pct", round(100 * P(t_wpa + d), 2))

# wait before first confirmation: victim cannot be mined for w s -> P = exp(-max(t-w,0)/T)
for wsec in (0, 10, 20.95, 60, 300, 600, 1800):
    rec(f"P_wait_{wsec}s_pct", round(100 * math.exp(-max(t_wpa - wsec, 0) / 600), 2))
# k-block inclusion (Erlang/Poisson): P_k = exp(-lam) * sum_{j<k} lam^j/j!, lam=t/T
lam = t_wpa / 600
for k in (1, 2, 3, 4, 6):
    pk = math.exp(-lam) * sum(lam**j / math.factorial(j) for j in range(k))
    rec(f"P_kblocks_{k}_pct", round(100 * pk, 3))
# multisig: sequential one fleet m*t vs parallel fleets
for mm in (1, 2, 3, 5):
    rec(f"P_multisig_seq_m{mm}_pct", round(100 * P(mm * t_wpa), 2))
    rec(f"multisig_seq_m{mm}_t_s", round(mm * t_wpa, 2))

# fee-auction economics: attacker replacement must pay >= victim fee + incremental relay.
# Attacker tx ~141 vB (P2WPKH 1-in/1-out-ish spend to self); victim fee = feerate * 141 vB (1-in/2-out).
# Steal is profitable iff UTXO value > attacker fee (attacker keeps value - fee). Break-even = fee.
for fr in (0.1, 1, 5, 20, 50, 100):
    victim_fee = fr * 141
    attacker_fee = victim_fee + 0.1 * 141 + 1  # full-RBF: exceed displaced fee + incremental relay (0.1 sat/vB since Core 29.1)
    rec(f"feerate_{fr}_breakeven_sats", round(attacker_fee, 1))
# fleet throughput: one fleet, sequential targets, 21 s each
rec("fleet_targets_per_block", round(600 / t_wpa, 2))
rec("fleet_targets_per_day", round(86400 / t_wpa, 1))

# ---------- (a2) physical-qubit error budget (independent derivation) ----------
# Per-machine qubit-cycles: logical qubits x cycles. Cycles = latency / 1 us cycle.
# Cloned machine worst case: 2 pre-key WPA + 1 post-key WPA + up to 3 bare PAs ~ 4 WPA-equivalents.
logical = 1457
for label, wpa_eq in (("cloned_machine", 4), ("indep_machine", 17), ("babbush_single_70M", None)):
    if wpa_eq is not None:
        cycles = wpa_eq * t_wpa / 1e-6
    else:
        cycles = 70e6 * 15  # 70M Toffoli x 15 cycles (15 us at 1 us cycle)
    qc = logical * cycles
    pL_req = 0.01 / qc  # >=99% success: expected logical failures <= 0.01
    rec(f"{label}_qubit_cycles", f"{qc:.3e}"); rec(f"{label}_pL_required", f"{pL_req:.3e}")
    # Fowler model pL = 0.1*(100*p)^((d+1)/2), p=1e-3 -> 0.1*0.1^((d+1)/2)
    d_req = 2 * math.log10(0.1 / pL_req) - 1
    rec(f"{label}_d_fowler", round(d_req, 1))
    d_int = math.ceil(d_req); d_int += (d_int % 2 == 0)
    rec(f"{label}_d_int", d_int)
    rec(f"{label}_data_physical_2d2", logical * 2 * d_int * d_int)
# Willow-measured suppression extrapolation: Lambda=2.14, d=7 pL=1.43e-3/cycle (Nature 2024)
for target in (1e-12, 1e-13):
    steps = math.log(1.43e-3 / target) / math.log(2.14)
    rec(f"willow_lambda_d_for_{target:.0e}", round(7 + 2 * steps, 1))
# Quantinuum Helios color-code Lambda=12, d=7 pL=5e-6/round (arXiv:2610.24077, Oct 2026)
for target in (1e-12, 1e-13):
    steps = math.log(5e-6 / target) / math.log(12)
    rec(f"helios_lambda_d_for_{target:.0e}", round(7 + 2 * steps, 1))
# Babbush yoked accounting: <500k physical / 1450 logical
rec("babbush_phys_per_logical", round(500000 / 1450, 1))
rec("fleet13_yoked_physical", 13 * 500000)
rec("fleet37_yoked_physical", 37 * 500000)
rec("fleet19_yoked_physical", 19 * 500000)
# T-state production: Babbush 500k T/s <-> 25k qubits (cultivation); Khattar machine 1.4M Toffoli/21 s
rec("khattar_toffoli_per_s", round(C_WPA / t_wpa, 0))
rec("cultivation_qubits_per_machine", round(25000 * (C_WPA / t_wpa) / 500000, 0))
# primed-state reuse bound: per-WPA failure prob at required pL; keys per priming at >=99% cumulative
# (each reuse adds 1 WPA of qubit-cycles on the primed eigenstate; failure if any logical error)
pL = 1e-13
qc_wpa = logical * (t_wpa / 1e-6)
p_fail_wpa = 1 - math.exp(-qc_wpa * pL)
rec("reuse_p_fail_per_wpa_at_pL1e-13", f"{p_fail_wpa:.3e}")
rec("reuse_keys_for_99pct_cumulative", int(math.log(0.99) / math.log(1 - p_fail_wpa)) if p_fail_wpa > 0 else None)
pL2 = 1e-12
pf2 = 1 - math.exp(-qc_wpa * pL2)
rec("reuse_p_fail_per_wpa_at_pL1e-12", f"{pf2:.3e}")
rec("reuse_keys_for_99pct_at_pL1e-12", int(math.log(0.99) / math.log(1 - pf2)) if pf2 > 0 else None)
# idle holding: primed fleet must run QEC while waiting; cycles per day per machine
rec("idle_cycles_per_day", f"{86400/1e-6:.3e}")
rec("idle_expected_failures_per_day_at_pL1e-13", round(logical * 86400e6 * 1e-13, 4))

# ---------- (c) exposure census re-sum (block 975,019, 2026-11-18) ----------
census = json.load(open("census-975019.json"))
tot_sats = sum(c["amount_sats"] for c in census["classes"].values())
tot_utxo = sum(c["utxo_count"] for c in census["classes"].values())
rec("census_resum_btc", round(tot_sats / 1e8, 2))
rec("census_header_btc", round(census["total_amount_sats"] / 1e8, 2))
rec("census_resum_utxos", tot_utxo)
exp_sats = sum(c["exposed_amount_sats"] for c in census["classes"].values())
rec("census_atrest_exposed_btc", round(exp_sats / 1e8, 2))
rec("census_atrest_pct", round(100 * exp_sats / tot_sats, 2))
for name, c in census["classes"].items():
    rec(f"census_{name}_btc", round(c["amount_sats"] / 1e8, 2))
    rec(f"census_{name}_exposed_btc", round(c["exposed_amount_sats"] / 1e8, 2))
    rec(f"census_{name}_spendonly_btc", round((c["amount_sats"] - c["exposed_amount_sats"]) / 1e8, 2))
rec("census_spendonly_total_btc", round((tot_sats - exp_sats) / 1e8, 2))
# issuance check at 975,019: 210000*(50+25+12.5+6.25) + (975019-840000+1)*3.125
issued = 210000 * (50 + 25 + 12.5 + 6.25) + (975019 - 840000 + 1) * 3.125
rec("issuance_at_975019_btc", issued)
rec("unclaimed_btc", round(issued - tot_sats / 1e8, 2))
# P2SH spend-only split is multisig-relevant: P2SH total 3,678,167 BTC; threshold unknown from census (Unknown)
# scale note: supply grows 3.125 BTC/block; census age in blocks computed at runtime from mempool sample if present

# ---------- (d) PQ-at-spend sizing (skill bench anchors first) ----------
def varint_len(n): return 1 if n < 0xfd else (3 if n <= 0xffff else 5)
def tx_vsize(inputs, outputs):
    # inputs: list of witness item byte-lengths per input; outputs: list of script lengths
    stripped = 4 + varint_len(len(inputs)) + sum(41 for _ in inputs) + varint_len(len(outputs)) \
        + sum(8 + varint_len(s) + s for s in outputs) + 4
    witness = 2 + sum(varint_len(len(items)) + sum(varint_len(len(i)) + len(i) for i in items) for items in inputs)
    weight = stripped * 4 + witness
    return math.ceil(weight / 4), weight
# anchors: P2TR key-path 1-in/2-out = 154 vB (sig 64 + ? P2TR keypath witness = 1 item 64B sig; outputs P2TR 34B)
v, _ = tx_vsize([[b"x" * 64]], [34, 34]); rec("anchor_p2tr_keypath_vb", v)
# P2WPKH 1-in/2-out = 141 vB (sig ~72 + pubkey 33; outputs P2WPKH 22B)
v, _ = tx_vsize([[b"x" * 72, b"x" * 33]], [22, 22]); rec("anchor_p2wpkh_vb", v)
# P2MR (BIP-360) script-path PQ spend: witness = PQ sig + script + control block.
# Script: OP_CHECKSIGPQ-style leaf approximated as 34B (32B pk hash + opcode + version) - stated assumption.
# Control block P2MR: 1B leaf version/flags? BIP-360 control block = 33 + 32*m? Use Taproot-like 33+32*depth, depth 0/1.
for name, sig in (("ML-DSA-44", 2420), ("ML-DSA-65", 3309), ("SLH-DSA-128s", 7856), ("SHRINCS-stateful~", 297)):
    for depth in (0, 1):
        cb = 33 + 32 * depth
        script = 34
        v, wt = tx_vsize([[b"x" * sig, b"x" * script, b"x" * cb]], [34, 34])
        rec(f"p2mr_{name}_depth{depth}_vb", v)
        rec(f"p2mr_{name}_depth{depth}_fee_multiple_vs154", round(v / 154, 2))
        rec(f"p2mr_{name}_depth{depth}_txs_per_block", int(1000000 // v))
# migration capacity: outputs to move (census UTXO count) at P2MR-MLDSA44 vsize vs legacy-input vsize
# Migration tx input is a LEGACY spend (~141-154 vB for 1-in/2-out); batched same-key: many inputs one tx.
# Upper bound txs/day at 1M vB/block, 144 blocks/day, 1-in/1-out legacy->P2MR (~110 vB assumed, stated)
for vb in (110, 141, 154):
    rec(f"migration_txs_per_day_at_{vb}vb", int(144 * 1000000 // vb))
    rec(f"migration_days_163658747outs_at_{vb}vb", round(163658747 / (144 * 1000000 // vb), 1))

# ---------- mempool value-at-risk sample (if fetched) ----------
if os.path.exists("mempool-sample.json"):
    ms = json.load(open("mempool-sample.json"))
    s = ms["sample"]
    vals = sorted(x["vin_sats"] / 1e8 for x in s if x["vin_sats"] > 0)
    rec("mempool_tip_height", ms["tip"]); rec("mempool_sample_txs", len(vals))
    if vals:
        import statistics
        rec("mempool_vin_btc_median", round(statistics.median(vals), 6))
        rec("mempool_vin_btc_p90", round(vals[int(0.9 * len(vals))], 4))
        rec("mempool_vin_btc_max", round(vals[-1], 4))
        # fleet picks top-28 inputs per block: sample has ~100 txs/block -> scale: top 28% of sampled value
        topk = vals[-28:] if len(vals) >= 28 else vals
        rec("mempool_top28_sample_vin_btc", round(sum(topk), 4))
        rec("mempool_sample_vin_total_btc", round(sum(vals), 4))
        rec("mempool_top28_value_share_pct", round(100 * sum(topk) / sum(vals), 2))
        for thr in (0.001, 0.01, 0.1, 1.0):
            rec(f"mempool_txs_vin_ge_{thr}btc", sum(1 for v in vals if v >= thr))
        rec("census_age_blocks_at_tip", ms["tip"] - 975019)
        rec("supply_growth_since_census_btc", round((ms["tip"] - 975019) * 3.125, 1))

R["_meta"] = {"script": "onsend_check.py", "run_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "paper": "arXiv:2612.13694v1 (2026-12-08)", "census_block": 975019}
json.dump(R, open("onsend-check.json", "w"), indent=1)
print("WROTE onsend-check.json")
