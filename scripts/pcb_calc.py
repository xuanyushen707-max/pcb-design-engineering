#!/usr/bin/env python3
"""Planning calculators for PCB design. Estimates only; verify with field solvers, fab data, standards and measurements."""

import argparse
import json
import math
import sys

C0 = 299_792_458.0
MU0 = 4e-7 * math.pi
RHO_CU_20 = 1.72e-8
TEMP_COEFF_DENOM = 234.5
K_EXTERNAL = 0.048
K_INTERNAL = 0.024
OZ_TO_UM = 35.0
MIL_TO_MM = 0.0254


def emit(payload, as_json):
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    for key, value in payload.items():
        if isinstance(value, float):
            print(f"{key}: {value:.6g}")
        elif isinstance(value, (list, dict)):
            print(f"{key}: {json.dumps(value, ensure_ascii=False)}")
        else:
            print(f"{key}: {value}")


def copper_resistivity(temp_c):
    return RHO_CU_20 * (TEMP_COEFF_DENOM + temp_c) / (TEMP_COEFF_DENOM + 20.0)


def ipc2221_k(layer):
    return K_EXTERNAL if layer == "external" else K_INTERNAL


def ipc2221_current(width_mm, copper_oz, delta_t, layer):
    width_mil = width_mm / MIL_TO_MM
    thick_mil = copper_oz * 1.378
    area_mil2 = width_mil * thick_mil
    current = ipc2221_k(layer) * (delta_t ** 0.44) * (area_mil2 ** 0.725)
    return {"current_a": current, "area_mil2": area_mil2, "width_mil": width_mil}


def ipc2221_width(current_a, copper_oz, delta_t, layer):
    thick_mil = copper_oz * 1.378
    area_mil2 = (current_a / (ipc2221_k(layer) * delta_t ** 0.44)) ** (1.0 / 0.725)
    width_mil = area_mil2 / thick_mil
    return {"width_mm": width_mil * MIL_TO_MM, "width_mil": width_mil, "area_mil2": area_mil2}


def voltage_drop(current_a, length_mm, width_mm, copper_oz, temp_c):
    rho = copper_resistivity(temp_c)
    thickness_m = copper_oz * OZ_TO_UM * 1e-6
    resistance = rho * (length_mm * 1e-3) / ((width_mm * 1e-3) * thickness_m)
    drop = current_a * resistance
    return {
        "resistance_ohm": resistance,
        "voltage_drop_mv": drop * 1e3,
        "power_loss_mw": current_a * drop * 1e3,
        "resistivity_ohm_m": rho,
    }


def via_resistance(barrel_diameter_mm, plating_um, length_mm, temp_c):
    rho = copper_resistivity(temp_c)
    resistance = rho * (length_mm * 1e-3) / (math.pi * (barrel_diameter_mm * 1e-3) * (plating_um * 1e-6))
    return {"resistance_mohm": resistance * 1e3, "note": "barrel metal only; pads/spreading/current distribution ignored"}


def microstrip_eps_eff(width_mm, height_mm, er):
    return (er + 1.0) / 2.0 + ((er - 1.0) / 2.0) / math.sqrt(1.0 + 12.0 * height_mm / width_mm)


def microstrip_z0(width_mm, height_mm, er, thickness_mm):
    return 87.0 / math.sqrt(er + 1.41) * math.log(5.98 * height_mm / (0.8 * width_mm + thickness_mm))


def coupled_diff_microstrip(z0_single, spacing_mm, height_mm):
    ratio = spacing_mm / height_mm
    z_diff = 2.0 * z0_single * (1.0 - 0.48 * math.exp(-0.96 * ratio))
    return {"z_diff_ohm": z_diff, "spacing_over_height": ratio}


def stripline_z0(width_mm, plane_spacing_mm, er, thickness_mm):
    return 60.0 / math.sqrt(er) * math.log(1.9 * plane_spacing_mm / (0.8 * width_mm + thickness_mm))


def delay_from_er_eff(er_eff, length_mm):
    tpd_ps_per_mm = 3.33564 * math.sqrt(er_eff)
    return {"tpd_ps_per_mm": tpd_ps_per_mm, "delay_ps": tpd_ps_per_mm * length_mm}


def critical_length(tr_ps, tpd_ps_per_mm, factor=6.0):
    return tr_ps / (factor * tpd_ps_per_mm)


def crosstalk_next(spacing, height):
    fraction = 1.0 / (1.0 + (spacing / height) ** 2)
    return {"next_fraction": fraction, "next_db": 20.0 * math.log10(fraction), "note": "microstrip rule-of-thumb; not sign-off"}


def skin_depth(freq_hz, rho=RHO_CU_20, mu_r=1.0):
    depth = math.sqrt(rho / (math.pi * freq_hz * MU0 * mu_r))
    return {"skin_depth_um": depth * 1e6, "surface_resistance_ohm_sq": rho / depth}


def dielectric_loss(freq_hz, er, tand):
    alpha_np_m = math.pi * freq_hz * math.sqrt(er) * tand / C0
    alpha_db_m = alpha_np_m * 8.685889638
    return {
        "alpha_np_per_m": alpha_np_m,
        "alpha_db_per_m": alpha_db_m,
        "alpha_db_per_mm": alpha_db_m / 1000.0,
        "note": "ideal homogeneous TEM approximation; not microstrip/full channel",
    }


def cap_srf(c_uf, esl_nh):
    c = c_uf * 1e-6
    esl = esl_nh * 1e-9
    return {"srf_hz": 1.0 / (2.0 * math.pi * math.sqrt(esl * c))}


def cap_impedance(freq_hz, c_uf, esl_nh, esr_ohm):
    c = c_uf * 1e-6
    esl = esl_nh * 1e-9
    x = 2.0 * math.pi * freq_hz * esl - 1.0 / (2.0 * math.pi * freq_hz * c)
    return {"impedance_ohm": math.hypot(esr_ohm, x), "reactance_ohm": x}


def pdn_target(ripple_v, step_a):
    return {"z_target_ohm": ripple_v / step_a, "z_target_mohm": ripple_v / step_a * 1e3}


def filter_values(r_ohm=None, l_uh=None, c_uf=None, c1_uf=None, c2_uf=None):
    out = {}
    if r_ohm is not None and c_uf is not None:
        out["rc_cutoff_hz"] = 1.0 / (2.0 * math.pi * r_ohm * c_uf * 1e-6)
    if l_uh is not None and c_uf is not None:
        l = l_uh * 1e-6
        c = c_uf * 1e-6
        z0 = math.sqrt(l / c)
        out.update({"lc_cutoff_hz": 1.0 / (2.0 * math.pi * math.sqrt(l * c)), "lc_z0_ohm": z0, "series_rlc_critical_r_ohm": 2.0 * z0, "parallel_rlc_critical_r_ohm": z0 / 2.0, "note": "ideal undamped LC; source/load/damping change response"})
    if l_uh is not None and c1_uf is not None and c2_uf is not None:
        l = l_uh * 1e-6
        out["pi_pole_ideal_voltage_source_hz"] = 1.0 / (2.0 * math.pi * math.sqrt(l * c2_uf * 1e-6))
        out["pi_pole_ideal_current_source_hz"] = 1.0 / (2.0 * math.pi * math.sqrt(l * c1_uf * 1e-6))
        out["pi_note"] = "pi filter depends on source/load impedance, damping and capacitor ESL; SPICE/S-parameters required"
    return out


def thermal_junction(ta_c, power_w, rth_total):
    return {"rth_total_c_per_w": rth_total, "temperature_rise_c": power_w * rth_total, "tj_c": ta_c + power_w * rth_total}


def ldo_loss(vin, vout, iout, iq=0.0):
    return vin * iq + (vin - vout) * iout


def thermal_via(length_mm, diameter_mm, plating_um, count=1, k_cu=385.0):
    area = math.pi * (diameter_mm * 1e-3) * (plating_um * 1e-6)
    single = (length_mm * 1e-3) / (k_cu * area)
    return {
        "single_via_rth_c_per_w": single,
        "parallel_rth_c_per_w": single / count,
        "note": "copper barrel only; spreading, solder fill, voids and TIM ignored",
    }


def self_test():
    r = ipc2221_current(0.5, 1.0, 10.0, "external")
    assert 1.40 < r["current_a"] < 1.50, r
    wi = ipc2221_width(0.5, 1.0, 10.0, "internal")
    assert 0.28 < wi["width_mm"] < 0.32, wi
    back = ipc2221_current(wi["width_mm"], 1.0, 10.0, "internal")
    assert abs(back["current_a"] - 0.5) < 1e-6, back
    v = voltage_drop(0.5, 20.0, 0.5, 1.0, 20.0)
    assert abs(v["resistance_ohm"] - 0.019655) < 2e-4, v
    vr = via_resistance(0.3, 25.0, 1.6, 20.0)
    assert 1.1 < vr["resistance_mohm"] < 1.25, vr
    z0 = microstrip_z0(0.35, 0.2, 4.2, 0.035)
    assert 47.0 < z0 < 51.0, z0
    eff = microstrip_eps_eff(0.35, 0.2, 4.2)
    assert 3.0 < eff < 3.3, eff
    zd = coupled_diff_microstrip(microstrip_z0(0.27, 0.2, 4.2, 0.035), 0.18, 0.2)["z_diff_ohm"]
    assert 88.0 < zd < 95.0, zd
    zs = stripline_z0(0.12, 0.4, 4.2, 0.035)
    assert 50.0 < zs < 53.0, zs
    d = delay_from_er_eff(4.0, 100.0)["delay_ps"]
    assert abs(d - 667.1) < 1.0, d
    assert abs(critical_length(1000.0, 6.0) - 27.7778) < 0.01
    ct = crosstalk_next(3.0, 1.0)
    assert abs(ct["next_fraction"] - 0.1) < 1e-12
    assert abs(skin_depth(1e9)["skin_depth_um"] - 2.087) < 0.02
    dl = dielectric_loss(1e9, 4.0, 0.02)
    assert abs(dl["alpha_np_per_m"] - 0.4192) < 0.002
    assert abs(cap_srf(1.0, 1.0)["srf_hz"] - 5.0329e6) < 1e4
    assert abs(cap_impedance(5.0329e6, 1.0, 1.0, 0.01)["impedance_ohm"] - 0.01) < 0.001
    assert abs(pdn_target(0.018, 0.5)["z_target_mohm"] - 36.0) < 1e-9
    f = filter_values(r_ohm=1000.0, c_uf=0.1)
    assert abs(f["rc_cutoff_hz"] - 1591.55) < 0.1
    f2 = filter_values(l_uh=10.0, c_uf=10.0)
    assert abs(f2["lc_cutoff_hz"] - 15915.49) < 1.0
    assert abs(f2["lc_z0_ohm"] - 1.0) < 1e-9
    p = ldo_loss(5.25, 3.3, 0.07, 55e-6)
    assert 0.13 < p < 0.14, p
    t = thermal_junction(40.0, p, 200.0)
    assert 65.0 < t["tj_c"] < 68.0, t
    tv = thermal_via(1.6, 0.3, 25.0, 1)["single_via_rth_c_per_w"]
    assert 170.0 < tv < 180.0, tv
    return 21


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument("--self-test", action="store_true", help="run built-in sanity checks")
    sub = parser.add_subparsers(dest="cmd")

    p = sub.add_parser("ipc2221", help="IPC-2221 empirical current/width estimate")
    p.add_argument("--width-mm", type=float, required=True)
    p.add_argument("--copper-oz", type=float, default=1.0)
    p.add_argument("--delta-t", type=float, default=10.0)
    p.add_argument("--layer", choices=["external", "internal"], default="external")
    p.add_argument("--current-a", type=float, default=None)

    p = sub.add_parser("vdrop", help="trace resistance, voltage drop and loss")
    p.add_argument("--current-a", type=float, required=True)
    p.add_argument("--length-mm", type=float, required=True)
    p.add_argument("--width-mm", type=float, required=True)
    p.add_argument("--copper-oz", type=float, default=1.0)
    p.add_argument("--temp-c", type=float, default=20.0)

    p = sub.add_parser("via", help="via barrel DC resistance")
    p.add_argument("--barrel-diameter-mm", type=float, required=True)
    p.add_argument("--plating-um", type=float, required=True)
    p.add_argument("--length-mm", type=float, required=True)
    p.add_argument("--temp-c", type=float, default=20.0)

    p = sub.add_parser("microstrip", help="microstrip/differential approximation and delay")
    p.add_argument("--width-mm", type=float, required=True)
    p.add_argument("--height-mm", type=float, required=True)
    p.add_argument("--er", type=float, required=True)
    p.add_argument("--thickness-um", type=float, default=35.0)
    p.add_argument("--gap-mm", type=float, default=None)
    p.add_argument("--rise-ps", type=float, default=None)

    p = sub.add_parser("stripline", help="stripline approximation and delay")
    p.add_argument("--width-mm", type=float, required=True)
    p.add_argument("--plane-spacing-mm", type=float, required=True)
    p.add_argument("--er", type=float, required=True)
    p.add_argument("--thickness-um", type=float, default=35.0)
    p.add_argument("--rise-ps", type=float, default=None)

    p = sub.add_parser("delay", help="propagation delay and critical length")
    p.add_argument("--er-eff", type=float, required=True)
    p.add_argument("--length-mm", type=float, required=True)
    p.add_argument("--rise-ps", type=float, default=None)

    p = sub.add_parser("crosstalk", help="microstrip first-order NEXT estimate")
    p.add_argument("--spacing", type=float, required=True)
    p.add_argument("--height", type=float, required=True)
    p.add_argument("--rise-ps", type=float, default=None)
    p.add_argument("--tpd-ps-mm", type=float, default=None)

    p = sub.add_parser("skin", help="skin depth and surface resistance")
    p.add_argument("--freq-hz", type=float, required=True)

    p = sub.add_parser("loss", help="ideal TEM dielectric loss estimate")
    p.add_argument("--freq-hz", type=float, required=True)
    p.add_argument("--er", type=float, required=True)
    p.add_argument("--tand", type=float, required=True)

    p = sub.add_parser("srf", help="capacitor self-resonant frequency")
    p.add_argument("--c-uf", type=float, required=True)
    p.add_argument("--esl-nh", type=float, required=True)

    p = sub.add_parser("capz", help="capacitor impedance at a frequency")
    p.add_argument("--freq-hz", type=float, required=True)
    p.add_argument("--c-uf", type=float, required=True)
    p.add_argument("--esl-nh", type=float, required=True)
    p.add_argument("--esr-ohm", type=float, default=0.01)

    p = sub.add_parser("pdn", help="PDN target impedance")
    p.add_argument("--ripple-v", type=float, required=True)
    p.add_argument("--step-a", type=float, required=True)

    p = sub.add_parser("filter", help="RC / LC / pi filter estimates")
    p.add_argument("--r-ohm", type=float, default=None)
    p.add_argument("--l-uh", type=float, default=None)
    p.add_argument("--c-uf", type=float, default=None)
    p.add_argument("--c1-uf", type=float, default=None)
    p.add_argument("--c2-uf", type=float, default=None)

    p = sub.add_parser("thermal", help="steady-state junction temperature estimate")
    p.add_argument("--power-w", type=float, required=True)
    p.add_argument("--ta-c", type=float, required=True)
    p.add_argument("--rth-ja", type=float, default=None)
    p.add_argument("--rth-jc", type=float, default=None)
    p.add_argument("--rth-cs", type=float, default=None)
    p.add_argument("--rth-sa", type=float, default=None)

    p = sub.add_parser("ldo", help="LDO loss and junction temperature estimate")
    p.add_argument("--vin", type=float, required=True)
    p.add_argument("--vout", type=float, required=True)
    p.add_argument("--iout", type=float, required=True)
    p.add_argument("--iq", type=float, default=0.0)
    p.add_argument("--ta-c", type=float, default=None)
    p.add_argument("--rth-ja", type=float, default=None)

    p = sub.add_parser("thermal-via", help="via barrel thermal resistance estimate")
    p.add_argument("--length-mm", type=float, required=True)
    p.add_argument("--diameter-mm", type=float, required=True)
    p.add_argument("--plating-um", type=float, required=True)
    p.add_argument("--count", type=int, default=1)

    sub.add_parser("safety", help="creepage/clearance method reminder (no numeric answer)")
    sub.add_parser("self-test", help="run built-in sanity checks")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    as_json = getattr(args, "json", False)

    if getattr(args, "self_test", False) or args.cmd == "self-test":
        n = self_test()
        print(f"self-test passed: {n} checks")
        return 0
    if not args.cmd:
        parser.print_help()
        return 2
    if args.cmd == "safety":
        emit(
            {
                "answer": "No numeric clearance/creepage is generated here.",
                "required_steps": [
                    "Identify applicable product safety standard, edition, market and certification body.",
                    "Determine working voltage (RMS, peak, DC, recurring peak, transient/rated impulse) and overvoltage category.",
                    "Determine insulation type required between each circuit/accessible part.",
                    "Determine pollution degree, material group/CTI, altitude and coating/potting validity.",
                    "Look up clearance and creepage from the current standard tables and apply measurement rules and tolerances.",
                    "Have a qualified safety engineer review; verify with hipot/insulation/leakage/creepage tests.",
                ],
            },
            as_json,
        )
        return 0

    if args.cmd == "ipc2221":
        out = ipc2221_current(args.width_mm, args.copper_oz, args.delta_t, args.layer)
        out["assumptions"] = "IPC-2221 empirical fit; natural convection; verify with IPC-2152/fab/thermal test"
        if args.current_a is not None:
            req = ipc2221_width(args.current_a, args.copper_oz, args.delta_t, args.layer)
            out["required_width_mm"] = req["width_mm"]
            out["current_margin_a"] = out["current_a"] - args.current_a
            out["margin_ratio"] = out["current_a"] / args.current_a
        emit(out, as_json)
    elif args.cmd == "vdrop":
        emit(voltage_drop(args.current_a, args.length_mm, args.width_mm, args.copper_oz, args.temp_c), as_json)
    elif args.cmd == "via":
        emit(via_resistance(args.barrel_diameter_mm, args.plating_um, args.length_mm, args.temp_c), as_json)
    elif args.cmd == "microstrip":
        t_mm = args.thickness_um * 1e-3
        z0 = microstrip_z0(args.width_mm, args.height_mm, args.er, t_mm)
        eps = microstrip_eps_eff(args.width_mm, args.height_mm, args.er)
        delay = delay_from_er_eff(eps, 1.0)
        out = {
            "z0_ohm_estimate": z0,
            "eps_eff_estimate": eps,
            "tpd_ps_per_mm": delay["tpd_ps_per_mm"],
            "bandwidth_0p35_over_tr_hz": (0.35 / (args.rise_ps * 1e-12) if args.rise_ps else None),
            "critical_length_mm": (critical_length(args.rise_ps, delay["tpd_ps_per_mm"]) if args.rise_ps else None),
            "assumption": "isolated microstrip approximation; no solder mask/air/adjacent copper; field solver required for production",
        }
        if args.gap_mm is not None:
            out.update(coupled_diff_microstrip(z0, args.gap_mm, args.height_mm))
        emit(out, as_json)
    elif args.cmd == "stripline":
        t_mm = args.thickness_um * 1e-3
        z0 = stripline_z0(args.width_mm, args.plane_spacing_mm, args.er, t_mm)
        tpd = 3.33564 * math.sqrt(args.er)
        out = {
            "z0_ohm_estimate": z0,
            "tpd_ps_per_mm": tpd,
            "critical_length_mm": (critical_length(args.rise_ps, tpd) if args.rise_ps else None),
            "assumption": "symmetric stripline approximation; plane spacing is total between reference planes; field solver required",
        }
        emit(out, as_json)
    elif args.cmd == "delay":
        out = delay_from_er_eff(args.er_eff, args.length_mm)
        if args.rise_ps is not None:
            out["critical_length_mm"] = critical_length(args.rise_ps, out["tpd_ps_per_mm"])
        emit(out, as_json)
    elif args.cmd == "crosstalk":
        out = crosstalk_next(args.spacing, args.height)
        if args.rise_ps is not None and args.tpd_ps_mm is not None:
            out["saturation_length_mm"] = args.rise_ps / (2.0 * args.tpd_ps_mm)
        emit(out, as_json)
    elif args.cmd == "skin":
        emit(skin_depth(args.freq_hz), as_json)
    elif args.cmd == "loss":
        emit(dielectric_loss(args.freq_hz, args.er, args.tand), as_json)
    elif args.cmd == "srf":
        emit(cap_srf(args.c_uf, args.esl_nh), as_json)
    elif args.cmd == "capz":
        emit(cap_impedance(args.freq_hz, args.c_uf, args.esl_nh, args.esr_ohm), as_json)
    elif args.cmd == "pdn":
        emit(pdn_target(args.ripple_v, args.step_a), as_json)
    elif args.cmd == "filter":
        emit(filter_values(args.r_ohm, args.l_uh, args.c_uf, args.c1_uf, args.c2_uf), as_json)
    elif args.cmd == "thermal":
        if args.rth_ja is not None:
            rth = args.rth_ja
        else:
            rth = (args.rth_jc or 0.0) + (args.rth_cs or 0.0) + (args.rth_sa or 0.0)
        emit(thermal_junction(args.ta_c, args.power_w, rth), as_json)
    elif args.cmd == "ldo":
        p = ldo_loss(args.vin, args.vout, args.iout, args.iq)
        out = {"power_w": p}
        if args.ta_c is not None and args.rth_ja is not None:
            out.update(thermal_junction(args.ta_c, p, args.rth_ja))
        emit(out, as_json)
    elif args.cmd == "thermal-via":
        emit(thermal_via(args.length_mm, args.diameter_mm, args.plating_um, args.count), as_json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
