#!/usr/bin/env python3
"""Validate the pcb-design-engineering skill package, links, coverage and demo data."""

import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFERENCES = [
    "pcb_fundamentals.md", "project_requirements.md", "component_placement.md", "interface_planning.md",
    "connector_mechanical_design.md", "routing_rules.md", "high_speed_design.md", "high_speed_interfaces.md",
    "via_design.md", "capacitor_decoupling.md", "power_integrity.md", "signal_integrity.md", "rf_design.md",
    "analog_mixed_signal.md", "switching_power_supply.md", "grounding_and_return_path.md", "emi_emc_esd.md",
    "thermal_design.md", "high_voltage_safety.md", "manufacturing_dfm.md", "assembly_dfa.md", "pcb_drc_rules.md",
    "pcb_calculations.md", "simulation_validation.md", "design_failure_cases.md", "pcb_review_checklist.md",
    "standards_reference.md",
]
TEMPLATES = [
    "pcb_design_review_template.md", "component_placement_table.md", "interface_planning_table.md",
    "pcb_stackup_template.md", "pcb_constraints_template.md", "pcb_drc_checklist.md",
    "pcb_manufacturing_checklist.md", "pcb_final_report_template.md",
]
DEMO = ROOT / "examples" / "usb_c_uart_bridge"
DEMO_FILES = [
    "README.md", "requirements_and_stackup.md", "component_placement_plan.md", "interface_planning.md",
    "layout_routing_constraints.md", "review_and_final_report.md", "demo_data.json", "bom.csv",
    "netlist_pinmap.csv", "floorplan.svg",
]

errors = []
warnings = []


def fail(message):
    errors.append(message)


def read(path):
    return Path(path).read_text(encoding="utf-8")


def check_required_files():
    required = [ROOT / "SKILL.md", ROOT / "README.md", ROOT / "LICENSE", ROOT / ".gitignore",
                ROOT / "scripts" / "pcb_calc.py", ROOT / "scripts" / "check_skill.py"]
    required += [ROOT / "references" / n for n in REFERENCES]
    required += [ROOT / "templates" / n for n in TEMPLATES]
    required += [DEMO / n for n in DEMO_FILES]
    for path in required:
        if not path.is_file():
            fail(f"missing file: {path.relative_to(ROOT)}")
        elif path.stat().st_size < 40:
            fail(f"file too small/empty: {path.relative_to(ROOT)}")
    for name in ("CHANGELOG.md", "INSTALLATION_GUIDE.md"):
        if (ROOT / name).exists():
            fail(f"extraneous root file: {name}")


def check_readme_license():
    readme = read(ROOT / "README.md")
    for kw in ("禁止商用", "PolyForm Noncommercial License 1.0.0", "PolyForm-Noncommercial-1.0.0", "立创", "官方手册"):
        if kw not in readme:
            fail(f"README.md missing keyword: {kw}")
    license_text = read(ROOT / "LICENSE")
    for kw in ("PolyForm Noncommercial License 1.0.0", "Noncommercial Purposes", "Copyright License"):
        if kw not in license_text:
            fail(f"LICENSE missing PolyForm Noncommercial keyword: {kw}")


def parse_frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, 0
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, 0
    meta = {}
    for line in lines[1:end]:
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    return meta, end + 1


def check_skill_md():
    path = ROOT / "SKILL.md"
    text = read(path)
    lines = text.splitlines()
    meta, body_start = parse_frontmatter(text)
    if meta is None:
        fail("SKILL.md frontmatter missing or malformed")
        return
    if meta.get("name") != ROOT.name:
        fail(f"SKILL.md name '{meta.get('name')}' does not match folder '{ROOT.name}'")
    desc = meta.get("description", "")
    if not desc:
        fail("SKILL.md description missing")
    elif len(desc) > 1024:
        fail(f"SKILL.md description too long: {len(desc)} chars")
    if len(lines) - body_start >= 500:
        fail(f"SKILL.md body too long: {len(lines) - body_start} lines (limit 500)")
    for marker in ("TO" "DO", "FIX" "ME", "[" "PLACE" "HOLDER]"):
        if marker.lower() in text.lower():
            fail(f"unresolved marker '{marker}' in SKILL.md")


def check_links_and_markers():
    md_files = [ROOT / "SKILL.md", ROOT / "README.md"] + sorted((ROOT / "references").glob("*.md")) + sorted((ROOT / "templates").glob("*.md")) + sorted(DEMO.glob("*.md"))
    link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    for path in md_files:
        text = read(path)
        for marker in ("TO" "DO", "FIX" "ME", "[" "PLACE" "HOLDER]"):
            if marker.lower() in text.lower():
                fail(f"unresolved marker '{marker}' in {path.relative_to(ROOT)}")
        in_code = False
        for lineno, line in enumerate(text.splitlines(), 1):
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            for target in link_re.findall(line):
                target = target.strip()
                if not target or target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                target = target.split("#", 1)[0]
                resolved = (path.parent / target).resolve()
                if not resolved.exists():
                    fail(f"broken link in {path.relative_to(ROOT)}:{lineno} -> {target}")


def check_coverage():
    expected_files = {ROOT / "references" / n for n in REFERENCES}
    actual_files = set((ROOT / "references").glob("*.md"))
    extra = actual_files - expected_files
    if extra:
        warnings.append(f"extra reference files: {', '.join(sorted(p.name for p in extra))}")
    expected_tpl = {ROOT / "templates" / n for n in TEMPLATES}
    extra_tpl = set((ROOT / "templates").glob("*.md")) - expected_tpl
    if extra_tpl:
        warnings.append(f"extra template files: {', '.join(sorted(p.name for p in extra_tpl))}")

    interfaces = read(ROOT / "references" / "high_speed_interfaces.md")
    interface_markers = [
        "## 1. USB 2.0", "## 2. USB 3.x", "## 3. USB Type-C", "## 4. HDMI", "## 5. DisplayPort",
        "## 6. PCI Express", "## 7. Ethernet", "## 8. RGMII", "## 9. RMII", "## 10. MIPI CSI-2 / DSI",
        "## 11. LVDS", "## 12. CAN / CAN FD", "## 13. RS-485", "## 14. DDR3 / DDR4 / DDR5",
        "### 14.1 DDR3", "### 14.2 DDR4", "### 14.3 DDR5", "## 15. SPI", "## 16. I2C", "## 17. UART",
        "## 18. SDIO / SD", "## 19. eMMC", "## 20. QSPI", "## 21. JESD204B / JESD204C",
    ]
    for marker in interface_markers:
        if marker not in interfaces:
            fail(f"high_speed_interfaces.md missing section: {marker}")
    for attr in ("规范/版本", "阻抗目标", "叠层/参考", "拓扑/线宽线距", "长度/时序", "过孔/换层/Stub", "端接/串扰/EMI", "连接器/ESD", "常见错误/验证"):
        count = interfaces.count(f"**{attr}**")
        if count < 21:
            fail(f"high_speed_interfaces.md attribute '{attr}' occurs {count} times (<21)")

    placement = read(ROOT / "references" / "component_placement.md")
    placement_markers = [
        "### 3.1 MCU", "### 3.2 CPU", "### 3.3 FPGA", "### 3.4 DDR", "### 3.5 Flash", "### 3.6 晶振",
        "### 3.7 DC-DC", "### 3.8 LDO", "### 3.9 ADC", "### 3.10 DAC", "### 3.11 运算放大器",
        "### 3.12 传感器", "### 3.13 射频芯片", "### 3.14 天线", "### 3.15 MOSFET", "### 3.16 IGBT",
        "### 3.17 二极管", "### 3.18 电流采样电阻", "### 3.19 去耦电容", "### 3.20 滤波电容",
        "### 3.21 TVS", "### 3.22 保险丝", "### 3.23 共模扼流圈", "### 3.24 连接器", "### 3.25 测试点",
    ]
    for marker in placement_markers:
        if marker not in placement:
            fail(f"component_placement.md missing category: {marker}")
    for attr in ("典型错误与后果",):
        low = placement.lower()
        if "典型错误" not in low:
            fail("component_placement.md missing typical-error statements")
    placement_sections = re.split(r"(?m)^### (3\.\d+ .*)$", placement)
    for i in range(1, len(placement_sections), 2):
        body = placement_sections[i + 1]
        if "参考平面" not in body:
            fail(f"component_placement.md category lacks reference-plane statement: {placement_sections[i].strip()}")

    iface_plan = read(ROOT / "references" / "interface_planning.md")
    for marker in ("板边优先原则与例外边界", "接口规划表", "典型接口位置指导", "| 12 |"):
        if marker not in iface_plan:
            fail(f"interface_planning.md missing: {marker}")

    cases = read(ROOT / "references" / "design_failure_cases.md")
    case_ids = re.findall(r"^## FC-(\d+)", cases, flags=re.MULTILINE)
    if len(case_ids) < 21:
        fail(f"design_failure_cases.md has only {len(case_ids)} cases")
    required_topics = [
        "去耦电容过远", "接地回路过长", "跨地分割", "差分不对称", "过孔阻抗突变", "蛇形线过度补偿", "长支线",
        "时钟靠近模拟电路", "热回路过大", "驱动回路过长", "反馈采样错误", "地平面切割", "大电流线过细",
        "接口位置不合理", "插头碰撞", "TVS 离接口过远", "天线净空不足", "BGA 扇出错误", "阻焊桥不足",
        "板边距离不足", "散热不足",
    ]
    for topic in required_topics:
        if topic not in cases:
            fail(f"design_failure_cases.md missing required topic: {topic}")
    for field in ("错误现象", "原因", "后果", "正确方案", "检查方法"):
        if cases.count(f"**{field}**") < 20:
            fail(f"design_failure_cases.md field '{field}' too few occurrences")

    calc = read(ROOT / "references" / "pcb_calculations.md")
    for kw in ("IPC-2221", "IPC-2152", "微带", "带状线", "传播延迟", "串扰", "PDN", "SRF", "RC", "LC", "热阻", "趋肤", "爬电", "电气间隙"):
        if kw not in calc:
            fail(f"pcb_calculations.md missing keyword: {kw}")

    hv = read(ROOT / "references" / "high_voltage_safety.md")
    for kw in ("IEC 60664-1", "污染等级", "CTI", "爬电距离", "电气间隙", "不得用固定"):
        if kw not in hv:
            fail(f"high_voltage_safety.md missing keyword: {kw}")

    drc = read(ROOT / "references" / "pcb_drc_rules.md")
    for kw in ("KiCad", "Altium", "DRC-01", "DRC-17", "`[FAB]`", "`[PROJ]`", "`[HEUR]`", "`[STD]`", "`[VENDOR]`"):
        if kw not in drc:
            fail(f"pcb_drc_rules.md missing keyword: {kw}")

    review = read(ROOT / "references" / "pcb_review_checklist.md")
    if "最终 10 项质量自检" not in review:
        fail("pcb_review_checklist.md missing final 10-item self-check")

    standards = read(ROOT / "references" / "standards_reference.md")
    for kw in ("USB 2.0 Specification", "USB 3.2 Specification", "USB Type-C", "HDMI Specification", "DisplayPort Standard",
               "PCI Express Base Specification", "IEEE 802.3", "JESD79-3", "JESD79-4", "JESD79-5", "JESD84-B51",
               "JESD204B", "JESD204C", "ISO 11898-2", "IEC 60664-1"):
        if kw not in standards:
            fail(f"standards_reference.md missing standard: {kw}")

    for name in ("component_placement.md", "interface_planning.md", "capacitor_decoupling.md", "high_speed_design.md",
                 "via_design.md", "grounding_and_return_path.md", "power_integrity.md", "switching_power_supply.md",
                 "pcb_drc_rules.md", "pcb_calculations.md"):
        txt = read(ROOT / "references" / name)
        if "错误" not in txt and "后果" not in txt:
            fail(f"{name} lacks error/consequence discussion")

    policy_docs = {
        "SKILL.md": ("立创", "LCSC", "缺失封装", "官方数据手册", "C 编号", "封装库与立创商城选型策略"),
        "README.md": ("禁止商用", "PolyForm Noncommercial License 1.0.0", "立创", "官方手册"),
        "references/project_requirements.md": ("立创", "LCSC", "Cxxxx", "官方数据手册", "IPC-7351"),
        "references/component_placement.md": ("立创", "缺失封装", "官方手册", "CP-00"),
        "references/assembly_dfa.md": ("6.5", "立创", "原厂官方", "IPC-7351", "1:1", "首件", "来源不明"),
        "references/manufacturing_dfm.md": ("4.1", "立创商城", "缺失封装", "官方手册"),
        "references/pcb_drc_rules.md": ("官方手册", "立创", "LCSC 编号", "自建封装"),
        "references/design_failure_cases.md": ("## FC-33", "## FC-34", "原厂官方", "立创商城"),
        "references/pcb_review_checklist.md": ("立创商城", "缺失封装", "原厂官方手册"),
        "templates/component_placement_table.md": ("2.1", "立创商城", "Cxxxx", "官方手册"),
        "templates/pcb_manufacturing_checklist.md": ("BM-07", "BM-08", "立创商城", "缺失封装"),
        "templates/pcb_drc_checklist.md": ("立创商城", "缺失封装", "DRC-18"),
        "templates/pcb_design_review_template.md": ("5.4", "立创商城", "缺失封装"),
        "templates/pcb_final_report_template.md": ("立创商城", "缺失封装", "| 11 |", "| 12 |"),
    }
    for rel_path, kws in policy_docs.items():
        txt = read(ROOT / rel_path)
        for kw in kws:
            if kw not in txt:
                fail(f"{rel_path} missing sourcing/footprint policy keyword: {kw}")


def check_demo():
    data = json.loads(read(DEMO / "demo_data.json"))
    for key in ("project", "title", "revision", "status", "board", "sources", "components", "interfaces", "pinmap", "invariants"):
        if key not in data:
            fail(f"demo_data.json missing key: {key}")
    board = data["board"]
    components = {}
    for comp in data["components"]:
        ref = comp.get("ref")
        if not ref:
            fail("component missing ref")
            continue
        if ref in components:
            fail(f"duplicate component ref: {ref}")
        components[ref] = comp
        for field in ("ref", "name", "package", "function_module", "role", "inputs", "outputs",
                      "must_be_near", "must_avoid", "risk", "region", "orientation", "basis",
                      "error_consequence", "in_bom"):
            if field not in comp or comp[field] in ("", None):
                fail(f"component {ref} missing field: {field}")
        for coord in ("x_mm", "y_mm"):
            val = comp.get(coord)
            if not isinstance(val, (int, float)):
                fail(f"component {ref} missing numeric {coord}")
        if all(isinstance(comp.get(c), (int, float)) for c in ("x_mm", "y_mm")):
            if not (0 <= comp["x_mm"] <= board["width_mm"] and 0 <= comp["y_mm"] <= board["height_mm"]):
                fail(f"component {ref} coordinate outside board: ({comp['x_mm']}, {comp['y_mm']})")
    if len(components) != 25:
        warnings.append(f"component count is {len(components)} (expected 25 in demo)")

    ifaces = {}
    allowed_edges = {"left", "right", "top", "bottom", "edge"}
    for iface in data["interfaces"]:
        ref = iface.get("ref")
        if ref not in components:
            fail(f"interface ref not in components: {ref}")
        if ref in ifaces:
            fail(f"duplicate interface ref: {ref}")
        ifaces[ref] = iface
        for field in ("ref", "name", "purpose", "direction", "connects_to", "external_contact", "edge",
                      "orientation", "cable_space", "protection", "mechanical", "shield_ground",
                      "silkscreen", "collision_check", "rationale"):
            if field not in iface or iface[field] in ("", None):
                fail(f"interface {ref} missing field: {field}")
        if iface.get("edge") not in allowed_edges:
            fail(f"interface {ref} invalid edge: {iface.get('edge')}")
        if iface.get("external_contact") and iface.get("edge") == "edge":
            fail(f"external interface {ref} must name a concrete board edge")

    pin_rows = []
    pin_to_net = {}
    net_to_pins = {}
    pins_by_ref = {}
    for block in data["pinmap"]:
        ref = block["ref"]
        if ref not in components:
            fail(f"pinmap ref not in components: {ref}")
        for p in block["pins"]:
            key = f"{ref}.{p['pin']}"
            if key in pin_to_net:
                fail(f"duplicate pin in JSON pinmap: {key}")
            if not p.get("net"):
                fail(f"pin {key} missing net")
            pin_to_net[key] = p["net"]
            net_to_pins.setdefault(p["net"], []).append(key)
            pins_by_ref.setdefault(ref, []).append(p["pin"])
            pin_rows.append((ref, p["pin"], p["name"], p["net"]))

    with (DEMO / "netlist_pinmap.csv").open(newline="", encoding="utf-8") as f:
        csv_rows = [(r["ref"], r["pin"], r["pin_name"], r["net"]) for r in csv.DictReader(f)]
    if csv_rows != pin_rows:
        fail(f"netlist_pinmap.csv differs from demo_data.json pinmap ({len(csv_rows)} vs {len(pin_rows)} rows)")
    if len(pin_rows) != 80:
        warnings.append(f"pin count is {len(pin_rows)} (expected 80 in demo)")

    with (DEMO / "bom.csv").open(newline="", encoding="utf-8") as f:
        bom_rows = list(csv.DictReader(f))
    bom_refs = [r["ref"] for r in bom_rows]
    expected_bom = [ref for ref, c in components.items() if c.get("in_bom")]
    if len(bom_refs) != len(set(bom_refs)):
        fail("bom.csv has duplicate refs")
    if set(bom_refs) != set(expected_bom):
        fail(f"bom.csv refs differ from in_bom components: {sorted(set(bom_refs) ^ set(expected_bom))}")
    if len(bom_rows) != 19:
        warnings.append(f"BOM item count is {len(bom_rows)} (expected 19 in demo)")
    required_bom_cols = {"lcsc_part_no", "lcsc_note", "footprint_source", "footprint_status"}
    if not bom_rows or not required_bom_cols.issubset(set(bom_rows[0].keys())):
        fail(f"bom.csv missing required sourcing/footprint columns: {sorted(required_bom_cols)}")
    for row in bom_rows:
        ref = row.get("ref")
        comp = components.get(ref, {})
        for field in ("lcsc_part_no", "lcsc_note", "footprint_source", "footprint_status"):
            if row.get(field) != comp.get(field):
                fail(f"bom.csv {ref}.{field} differs from demo_data.json")
            if not row.get(field):
                fail(f"bom.csv {ref}.{field} is empty")
    verified_refs = {r["ref"] for r in bom_rows if re.fullmatch(r"C\d{3,}", str(r.get("lcsc_part_no", "")))}
    pending_refs = {r["ref"] for r in bom_rows} - verified_refs
    if len(verified_refs) < 10:
        fail(f"demo BOM has only {len(verified_refs)} LCSC candidate codes (expected most items, >=10)")
    policy = data.get("sourcing_policy", {})
    if set(policy.get("candidate_verified_refs", [])) != verified_refs:
        fail("sourcing_policy.candidate_verified_refs differs from BOM C-number refs")
    if set(policy.get("pending_refs", [])) != pending_refs:
        fail("sourcing_policy.pending_refs differs from BOM pending refs")
    for comp in components.values():
        if not comp.get("in_bom"):
            if "lcsc_part_no" not in comp:
                fail(f"non-BOM component {comp.get('ref')} missing lcsc_part_no field")
    if not any(s.get("item") == "LCSC sourcing candidates" for s in data.get("sources", [])):
        fail("demo_data.json sources missing LCSC sourcing candidates entry")

    for inv in data["invariants"]:
        iid = inv.get("id", "?")
        kind = inv.get("type")
        if kind == "net_has_exact":
            actual = set(net_to_pins.get(inv["net"], []))
            expected = set(inv["pins"])
            if actual != expected:
                fail(f"{iid} net_has_exact {inv['net']} mismatch: missing={sorted(expected-actual)} extra={sorted(actual-expected)}")
        elif kind == "net_has":
            actual = set(net_to_pins.get(inv["net"], []))
            missing = set(inv["pins"]) - actual
            if missing:
                fail(f"{iid} net_has {inv['net']} missing pins: {sorted(missing)}")
        elif kind == "pin_net":
            actual = pin_to_net.get(inv["pin"])
            if actual != inv["net"]:
                fail(f"{iid} pin_net {inv['pin']} expected {inv['net']} got {actual}")
        elif kind == "pins_not_in_net":
            for pin in inv["pins"]:
                if pin not in pin_to_net:
                    fail(f"{iid} pin missing: {pin}")
                elif pin_to_net[pin] in inv["forbidden_nets"]:
                    fail(f"{iid} pin {pin} tied to forbidden net {pin_to_net[pin]}")
        elif kind == "interface_edges":
            for ref, edge in inv["expected"].items():
                if ref not in ifaces or ifaces[ref].get("edge") != edge:
                    fail(f"{iid} interface {ref} edge expected {edge} got {ifaces.get(ref, {}).get('edge')}")
        elif kind == "interface_external":
            for ref in inv["require_true"]:
                if ref not in ifaces or ifaces[ref].get("external_contact") is not True:
                    fail(f"{iid} interface {ref} must have external_contact=true")
        elif kind == "component_pin_count":
            count = len(pins_by_ref.get(inv["ref"], []))
            if count != inv["count"]:
                fail(f"{iid} component {inv['ref']} pin count {count} != {inv['count']}")
        else:
            fail(f"{iid} unknown invariant type: {kind}")

    placement_doc = read(DEMO / "component_placement_plan.md")
    for ref in components:
        if not re.search(rf"(?<![A-Za-z0-9_]){re.escape(ref)}(?![A-Za-z0-9_])", placement_doc):
            fail(f"component_placement_plan.md does not mention component {ref}")
    iface_doc = read(DEMO / "interface_planning.md")
    for ref in ("J1", "J2", "D1", "TP1"):
        if ref not in iface_doc:
            fail(f"interface_planning.md does not mention interface {ref}")
    for kw in ("外接", "插拔", "连接对象", "保护", "丝印", "板边"):
        if kw not in iface_doc:
            fail(f"interface_planning.md missing keyword: {kw}")

    readme = read(DEMO / "README.md")
    for kw in ("J1", "J2", "U1", "CH340C", "USBLC6-2SC6", "AP2112K", "not fabricated", "立创", "LCSC", "C2765186", "原厂官方手册"):
        if kw not in readme:
            fail(f"demo README.md missing keyword: {kw}")
    demo_doc_keywords = {
        "requirements_and_stackup.md": ("立创", "C2765186", "Q8", "官方数据手册"),
        "component_placement_plan.md": ("立创", "C2765186", "Q8", "官方手册"),
        "layout_routing_constraints.md": ("D-12", "立创", "C2765186", "官方手册"),
        "review_and_final_report.md": ("立创", "C2765186", "F-11", "Q8", "官方手册", "| 11 |", "| 12 |"),
    }
    for fname, kws in demo_doc_keywords.items():
        txt = read(DEMO / fname)
        for kw in kws:
            if kw not in txt:
                fail(f"demo {fname} missing sourcing/footprint keyword: {kw}")

    svg = read(DEMO / "floorplan.svg")
    if "<svg" not in svg or "</svg>" not in svg:
        fail("floorplan.svg is not valid SVG text")
    for kw in ("J1", "J2", "U1", "USB", "UART", "38", "16"):
        if kw not in svg:
            fail(f"floorplan.svg missing keyword: {kw}")


def check_calc():
    script = ROOT / "scripts" / "pcb_calc.py"
    proc = subprocess.run([sys.executable, str(script), "--self-test"], capture_output=True, text=True)
    if proc.returncode != 0 or "passed" not in proc.stdout:
        fail(f"pcb_calc.py --self-test failed: {proc.stdout.strip()} {proc.stderr.strip()}")
    else:
        print(f"[ok] calculator: {proc.stdout.strip()}")


def main():
    check_required_files()
    check_skill_md()
    check_readme_license()
    check_links_and_markers()
    check_coverage()
    check_demo()
    check_calc()
    refs_count = len(list((ROOT / "references").glob("*.md")))
    tpl_count = len(list((ROOT / "templates").glob("*.md")))
    total_lines = sum(len(read(p).splitlines()) for p in list((ROOT / "references").glob("*.md")) + list((ROOT / "templates").glob("*.md")) + [ROOT / "SKILL.md"] + list(DEMO.glob("*.md")))
    print(f"[summary] references={refs_count} templates={tpl_count} markdown_lines={total_lines} demo_files={len(DEMO_FILES)}")
    if warnings:
        for w in warnings:
            print(f"[warn] {w}")
    if errors:
        for e in errors:
            print(f"[fail] {e}")
        print(f"RESULT: FAIL ({len(errors)} errors)")
        return 1
    print("RESULT: PASS (0 errors)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
