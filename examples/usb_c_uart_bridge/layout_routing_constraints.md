# 布局、布线与约束（usb_c_uart_bridge）

> 状态：规划约束示范；无实际 PCB 文件/DRC 执行，所有“通过”仅指规划阶段检查，不替代 EDA DRC/CAM/实测。叠层/线宽/阻抗为假设，待板厂确认。

## 1. 板级设置与叠层引用

- 板框 38.0 × 16.0 mm，R1.0 圆角，4 层，板厚 1.6 mm（目标）；H1/H2 NPTH 2.2 mm，禁布半径 2.1 mm（中心 (31.5,2.8)/(31.5,13.2)）。
- 假设叠层（待板厂替换，见 `requirements_and_stackup.md` §5）：L1 Top（1 oz，器件/USB 差分/UART/局部电源）→ PP 0.20 mm → L2 GND 完整平面（0.5 oz）→ Core 1.06 mm → L3 3V3 局部铜皮（0.5 oz）→ PP 0.20 mm → L4 Bottom（1 oz，GND 铺地/可选低速 strap）。
- 关键参考：USB_DP/USB_DM 与 UART/CC/LED 均走 **L1，参考 L2 完整 GND**；L2 不分割、不在 USB 下方开槽/挖空；U4/去耦/J1 屏蔽脚地过孔直接到 L2。
- 晶振：**无**（CH340C 内置时钟）；无高压/隔离带/天线/RF/大电流电机驱动。

## 2. 网络类别与布线约束

| 规则 ID | 网络/类 | 类型 | 线宽/间距（L1，1 oz） | 阻抗/等长/拓扑 | 参考/换层/过孔 | 串联/端接/保护 | 来源/依据 | 验证/状态 |
|---|---|---|---|---|---|---|---|---|
| NC-USB | USB_DP、USB_DM | USB 2.0 Full Speed 差分 | 占位 w=0.27 mm / s=0.18 mm（**必须由板厂叠层场求解替换**；单端 45 Ω 参考） | 差分 **90 Ω ±15%**；点对点；D+/D− 同层、对称、同一对过孔数（本设计 **0 过孔**）；几何长度差目标 **≤0.5 mm**（项目目标，FS 非规范强制；最终按 PHY/场求解）；无分支/无 stub | L1 参考 L2 GND；不换层；无测试点；U4 flow-through：D+ 进 1 出 6、D− 进 3 出 4；J1 处 A6/B6、A7/B7 就近短接后成对走线 | 按 CH340 手册 UD+/UD− **不串电阻**；U4 3.5 pF 低电容；C4 100 nF；线缆侧 VBUS 保护 C4/U4.5/F1 | USB 2.0 规范 90 Ω±15%；WCH CH340DS1；ST DS4260；`pcb_calc.py` 估算 Zdiff≈91.5 Ω | 待板厂场求解/阻抗条/TDR；DRC 差分规则；**未执行** |
| NC-VBUS | VBUS_RAW、5V_FUSED | 5 V 电源入口/保护 | **0.50 mm** 主干（1 oz 外层），间距 ≥0.25 mm；F1/U4/C4 焊盘处局部加宽/短连接 | 不要求阻抗；J1 VBUS → U4.5/C4 → F1.1；F1.2 → C5/U2.1(U2.3)/TP3；路径短、环路小；U4.5 在 F1 之前（连接器侧） | 尽量 L1 短连线；需要换层时 ≥2 个电源过孔（0.30/0.60 mm）或按载流增孔；L2 地回流连续 | F1 0.5 A hold/1 A trip/≥6 V；C4 100 nF 16 V X7R；C5 1 µF 16 V X7R | IPC-2221 估算：0.5 mm@1 oz 外层≈1.45 A；0.5 A/20 mm/85 °C ΔV≈12.3 mV；保护顺序按 USB 入口实践 | 压降/温升/板厂能力复核；DRC 线宽规则；**未实测** |
| NC-3V3 | 3V3 | 3.3 V 电源/分配 | **0.40 mm** 主干 + L3 3V3 局部铜皮；间距 ≥0.20 mm | 不要求阻抗；U2.5 → C6（紧邻）→ C3 bulk → U1.16/U1.4 → J2.2/R3/R4/TP4；LDO FB 无（固定输出）；避免细颈/长绕线 | 去耦 C1（U1.16）、C2（U1.4）GND 过孔紧邻焊盘；电源过孔 ≥1–2 个 0.30/0.60 mm；L3 铜皮不切割 L2 | U2 AP2112K-3.3；C6 1 µF 紧邻 VOUT；C3 4.7 µF 10 V X7R 0805；C1/C2 100 nF；EN 接 VIN；pin4 NC | AP2112K 数据手册；预算 70 mA；`pcb_calc.py` | 压降/温升/DC bias 有效容量/热测 TBD；DRC；**未实测** |
| NC-UART | U1_TXD、TXD_HDR、U1_RXD、RXD_HDR | 3.3 V TTL UART ≤2 Mbps | 0.20 mm 宽/0.20 mm 距；走线总长目标 <30 mm；远离 USB 差分并行/噪声 | 点对点，无分支/长 stub；不要求等长（≤2 Mbps、短距）；源端串阻 R5/R6 22 Ω；R3 10 kΩ 在 U1_RXD 侧上拉至 3V3；TX/RX 交叉丝印 | L1 参考 L2；可少量换层（优 L1 直连）；过孔加回流地；无测试 stub（测试用 J2 引脚） | R5/R6 22 Ω ±1%；R3 10 kΩ ±1%；J2 3.3 V TTL ONLY | CH340C UART 接口；UART 信号完整性实践 | 0.2 mm 制造规则+DRC；上电/环回/2 Mbps 边沿测试 TBD |
| NC-CC | CC1、CC2 | USB-C Sink CC | 0.20 mm/0.20 mm；走线短（≤~5 mm 量级，按 J1–R 位置）；CC1/CC2 独立、不交叉/不共电阻 | 不要求受控阻抗；不挂长 stub/电容/PD；R1/R2 各自 5.1 kΩ ±1% 到 GND；GND 过孔近 R1/R2 | L1 短连 J1.A5/B5 → R1/R2 → GND via；远离 USB 差分耦合 | R1/R2 5.1 kΩ ±1%；ESD 主要靠 U4（仅 D+/D−/VBUS；CC 若测试需要再加低电容 ESD，当前无） | USB Type-C Sink Rd 规范；ST/接口参考 | 原理/网表不变量（CC1/CC2 独立）；DRC；**未实测** |
| NC-STRAP | U1 straps/NC | 固定电平/NC | 0.20 mm/0.20 mm；短连接至 3V3/GND | pin9 GND、pin10/11/12 3V3、pin15 GND；pin7/8/13/14 NC 悬空，不布线/不接铜；U2.4 NC；J1 SBU1/2 NC | 可经 L4 低速跳线或顶层短连（若交叉）；不跨 L2 分割/不靠近 USB 差分 | 无 | CH340C 数据手册；`demo_data.json` 不变量 | 网表不变量（已机检）；DRC 未连接项需区分 NC；**未执行 EDA DRC** |
| NC-LED | LED_A | LED 指示 | 0.20 mm/0.20 mm；短 | 3V3 → R4 1 kΩ → LED_A → D1 → GND；约 1.2 mA | L1 短连；近 GND via | R4 1 kΩ ±1%；D1 绿色 0603 | 限流计算；指示灯规则 | 极性/丝印目检；功耗可忽略 |
| NC-GND | GND | 地/回流/屏蔽 | L2 完整平面；L1 局部铺地/GND 过孔；热焊盘连接按工艺 | L2 不分割；U4.2 ≥2 个 GND 过孔（近 pin）；C1/C2/C4/C5/C6 的 GND 过孔紧邻焊盘；J1 屏蔽/固定脚多过孔到 L2；H1/H2 禁布内无铜/过孔 | 每层换层加回流地过孔；J1/U4/C4 保护回路面积最小；无 USB 跨分割 | 无 PE（塑壳）；机壳地不适用 | grounding_and_return_path.md；emi_emc_esd.md | 平面/回流人工检查+DRC Keepout；**未执行实际版图检查** |

**布线优先级（Gate 4）**：① U4 入口与 USB_D± 差分直通 J1→U4→U1（L1 同层、无过孔、无分支）；② 电源热回路：J1 VBUS→U4.5/C4→F1→C5→U2→C6→C3；③ U1 pin16/pin4 去耦与地过孔、R3/R5/R6 UART；④ CC1/CC2、straps、LED、测试点；⑤ L2 地平面/L3 3V3 铜皮/L4 地铺铜及缝合过孔。先关键后普通；不用自动布线处理 USB/入口/去耦/返回路径。

## 3. 过孔、铜皮与 Keepout 规则

| 规则 | 值/做法 | 类别 | 说明/验证 |
|---|---|---|---|
| 信号过孔 | 钻孔 0.30 mm / 焊盘 0.60 mm / 单边孔环 0.15 mm（≥0.13 mm 示例能力）；孔到铜 ≥0.25 mm；孔到板边 ≥0.50 mm | `[FAB]`/`[PROJ]` | USB 差分 **不用过孔**；UART/strap/LED 低速可按需；每处换层加 GND 回流过孔；打样前板厂 DFM |
| 电源/地过孔 | 0.30/0.60 mm 起步；U4.2/C1/C2/C4/C5/C6 地端各 ≥1–2 个就近过孔；U2/J1 按载流/热加孔 | `[PROJ]` | 70 mA 级电流下 0.30 mm 过孔电阻≈1.2–1.5 mΩ（`pcb_calc.py via`），多孔裕量足；最终按载流/热/板厂 |
| 热过孔/Via-in-Pad | 本设计 **不使用 Via-in-Pad**；若后续 U2/LDO 散热需热过孔，经膏/塞孔/回流评估，不用未塞孔盘中孔 | `[VENDOR]`/`[FAB]` | 见 `via_design.md`；SOT-25 散热以铜皮/热连接为主，热测 TBD |
| 铜皮/覆铜 | L1 局部铺地/电源；L2 完整 GND；L3 3V3 局部铜皮（仅在电源/核心区，不承载高速参考）；L4 GND 铺铜；删孤岛/细长铜/尖角；铜到板边 ≥0.50 mm（J1 机械/屏蔽脚例外，按 Q1 图纸） | `[PROJ]`/`[FAB]` | 覆铜后检查孤岛/热焊盘/窄颈/平面连通；铜平衡/假铜按板厂 DFM |
| Keepout | H1/H2 禁布圆 R=2.1 mm（无铜/无器件/无走线）；J1/J2 插头/线缆包络；J1 板边机械焊盘例外；无天线/高压 Keepout | `[PROJ]` | 3D/1:1/EDA Keepout；待 Q1/Q4 |
| 隔离/安规 | 无高压/隔离带；USB 5 V SELV；仍保持 5 V 轨与 3.3 V 逻辑的间距/保护/极性正确 | `[PROJ]` | 不适用 IEC 60664-1 高压间距；若改为市电/高压需重新按标准评估 |

## 4. 阻抗/微带规划计算（`pcb_calc.py`，供约束参考）

```bash
python scripts/pcb_calc.py microstrip --width-mm 0.27 --height-mm 0.20 --er 4.2 --thickness-um 35 --gap-mm 0.18 --rise-ps 1000
# z0_ohm_estimate: 57.3482; eps_eff_estimate: 3.1088; tpd_ps_per_mm: 5.88133; z_diff_ohm: 91.4926
python scripts/pcb_calc.py ipc2221 --width-mm 0.5 --copper-oz 1 --delta-t 10 --layer external --current-a 0.5
# current_a: 1.44692; required_width_mm: 0.115465; margin_ratio: 2.89385
python scripts/pcb_calc.py ldo --vin 5.25 --vout 3.3 --iout 0.0667 --iq 55e-6 --ta-c 70 --rth-ja 200
# power_w: 0.130354; temperature_rise_c: 26.0708; tj_c: 96.0708
```
> 以上是假设叠层/热阻下的规划估算，不是板厂阻抗或实测结温；必须由板厂叠层+场求解、热仿真/实测替换（Q6）。

## 5. DRC 规则基线（示例，待板厂确认 → 写入 EDA）

| 规则 ID | 项目 | 示例基线（`[FAB]`/`[PROJ]`） | KiCad 实现位置 | Altium 实现位置 | 本板应用/例外 |
|---|---|---|---|---|---|
| D-01 | 最小线宽/间距 | 0.15/0.15 mm（外层/内层）；USB 占位 0.27/0.18；VBUS 0.50；3V3 0.40；低速 0.20 | Board Setup → Rules → Constraints/Net Classes/Custom Rules | Design → Rules → Width/Clearance（Net/Class 查询） | USB/UART/电源类另设；0.15 仅全局硬限 |
| D-02 | 最小钻孔/过孔/孔环 | 钻孔 ≥0.30 mm；过孔 0.30/0.60 mm；孔环 ≥0.13 mm；孔到铜 ≥0.25 mm；孔到孔按板厂 | Constraints → Hole Size/Annular Ring；Footprint | Manufacturing → Hole Size/Hole to Hole/Copper to Hole | H1/H2 NPTH 2.2 mm 单独封装；F1/J1/J2 按厂商焊盘 |
| D-03 | 铜/走线到板边/孔/槽 | 铜到板边 ≥0.50 mm；H1/H2 禁布 R=2.1 mm 无铜/器件；J1 机械/屏蔽脚贴边例外（Q1 图纸） | Constraints → Copper to Edge；Rule Area Keepout | Board Outline Clearance/Keepout/Region | J1 屏蔽/固定脚标例外并记录豁免；其他网络不可贴边 |
| D-04 | 丝印 | 线宽/高按板厂（示例 0.15/0.8 mm）；到焊盘/开窗 ≥0.15 mm；不压焊盘/过孔/不开窗；极性/针脚/电压警示可读 | Constraints/Silk to Pad；DFM 检查 | Manufacturing → Silk to Solder Mask/Silk over Pad | J1/J2/D1/TP 标签避开焊盘/插头包络 |
| D-05 | 阻焊桥/开窗 | 阻焊桥 ≥0.10 mm（按板厂/颜色）；U1 SOP-16 1.27 mm、0603/0805 焊盘按厂商/板厂确认；测试点/屏蔽脚开窗按需 | Footprint 阻焊开窗/DFM | Solder Mask Sliver/Opening | 待板厂 DFM；细间距桥连风险低但需确认 |
| D-06 | 差分/阻抗/等长 | USB 90 Ω±15%（场求解更新 w/s）；不串阻；对内 0 过孔；长度差目标 ≤0.5 mm；无分支/stub | Net Class Diff Pair/Width/Gap/Length；Custom Rules | Diff Pairs/Matched Lengths/Max-Min/xSignals | 需实际场求解后设 w/s；阻抗条/TDR 计划 |
| D-07 | 电源线宽 | VBUS_RAW/5V_FUSED ≥0.50 mm；3V3 ≥0.40 mm；过孔/瓶颈按载流；间距 ≥0.20–0.25 mm | Net Class Track Width/Via Size | Routing → Width/Net Class | 以最坏电流/压降/温升复核；不是固定值 |
| D-08 | 未连接/短路/网络错误 | 所有网络布通；NC 项（U1.7/8/13/14、U2.4、J1.A8/B8）明确不连接；TCP 不短接 | DRC Unconnected/Shorting + Update PCB | Un-Routed Net/Short-Circuit/Modified Net/ECO | 机检 23 条不变量+网表；EDA DRC 待实际版图 |
| D-09 | 孤岛/平面/热焊盘 | L2 完整 GND；删死铜/孤岛/细长铜；热焊盘连接/宽颈检查；L3 3V3 不割 L2 | Zone 设置/Remove Islands/DRC | Polygon Pour/Plane Connect | 覆铜后人工/规则检查 |
| D-10 | 器件/装配/3D/机械 | Courtyard/3D 无重叠；H1/H2/J1/J2 包络；R3/C2/R5/R6 距 H2 禁布 ≥0.5 mm 目标；测试点可达 | Footprint Courtyard/3D Viewer | Component Clearance/3D/Board Outline | 需真实封装/外壳 3D（Q1/Q4）；当前为规划坐标 |
| D-11 | 高压/安规 | N/A（无高压/市电）；5 V SELV；USB 绝缘/隔离不适用 | — | — | 若改市电/高压，必须按 `high_voltage_safety.md` 重新评估 |
| D-12 | 选型/立创商城与封装库（新增 `[PROJ]`/`[VENDOR]`） | 大部分元件优先立创商城可采购；BOM 记录 C 编号+厂牌+完整 MPN+精确封装+库存/价格/MOQ（核对日期）+替代/例外（当前 12/19 候选、7 项待选；**不得编造 C 编号**）；LCSC 编号与 MPN/封装/引脚一致；缺失/变体不符封装按原厂官方手册/封装图/推荐焊盘建库（无推荐焊盘时封装图+IPC-7351 并明示假设），完成来源/版本/引脚映射/1:1/3D/DRC 测试板/首件 | BOM 选型表/立创实时页；封装库版本/库审核表 | BOM/库规则/BOM 差异检查；封装库审核/ECO | 候选均需实时复核；J1 候选 C2765186 待官方图纸/推荐焊盘/3D 核验；封装未确认/未建库前不得出生产 BOM/Gerber |

**规划豁免/例外记录**：
- EX-01：J1 屏蔽/固定焊盘贴板边且超出普通铜到板边 0.50 mm 规则——依据连接器厂商图纸（待 Q1 提供）与板厂确认；当前为占位例外，未签核。
- EX-02：J2 默认内部服务口、不加专用 ESD 阵列——条件：外壳不外露、仅工厂/维修接线；若 Q2 改为外露，则必须增加低电容 ESD/防倒灌评估并更新 BOM/布局。
- EX-03：USB 差分不做长度精确等长，只控 ≤0.5 mm 项目目标——依据 Full Speed 12 Mbps 不要求 High Speed 级等长；仍保持对称/无过孔/完整参考；若改 High Speed 需重做预算。
- 以上均为**规划条件**，不是已批准生产豁免。

## 6. 验证计划（尚未执行，明确 TBD）

| 编号 | 验证项 | 方法/判据 | 状态 |
|---|---|---|---|
| VP-01 | 叠层/阻抗 | 板厂叠层确认+场求解（含阻焊/铜厚）→更新 w/s；拼板阻抗条；打样 TDR 90 Ω±15% | **未执行**（设计阶段，无板厂/样机） |
| VP-02 | 自动/人工 DRC | 实际封装/外壳/3D 导入后跑 DRC/3D/Keepout/Courtyard；Blocker 清零 | **未执行**（无 PCB 文件） |
| VP-03 | 电源/上电 | 限流源上电；测 TP2≈5 V、TP3≈5 V−F1 压降、TP4≈3.3 V±2%；纹波/负载 0→45 mA 瞬态；LDO 温升/热像 | **未执行**（规划） |
| VP-04 | USB/枚举 | 连接 PC：正反插均枚举（CC1/CC2 独立有效）；USB 2.0 FS 通信；可选眼图/近场 | **未执行**；全速功能验证计划 |
| VP-05 | UART | 环回/115200–921600 或最高 2 Mbps 误码；TX/RX 交叉；RXD 浮空不产生乱码；5 V 误接防护仅靠标识/操作（无电气防5V） | **未执行**；注意 5 V 误接会损坏，需 SOP/夹具防呆 |
| VP-06 | ESD/EMC/热 | ESD 接触/空气预扫（重点 J1）；近场/传导/辐射预兼容；LDO/U1/D1 温升；外壳/导光/3D 装配 | **未执行**；非认证 |
| VP-07 | 制造/组装 | 板厂 DFM/EQ、首件/AOI/目检/ICT TP1–TP4/FCT、分板/翘曲/焊接 | **未执行**；待 Q1/Q4/Q6 |
| VP-08 | 选型/立创/封装库 | 12 项候选 C 编号实时复核库存/封装/参数；7 项待选（J2/F1/D1/R4/C3/C5/C6）；候选/缺失封装按原厂官方手册建库并完成引脚映射/1:1/3D/DRC/首件；J1 C2765186 官方图纸/推荐焊盘核验 | **未执行**（无采购复核/库审核/样机）；不得编造 C 编号或来源不明封装 |

## 7. 约束审查结论

- 约束覆盖 USB 差分/90 Ω、VBUS/3V3 线宽与保护、UART 串阻/上拉、CC 独立、NC/strap、地/去耦、过孔、铜皮/Keepout、DRC 基线、豁免与验证计划；**规划层面自洽**。
- 未完成：板厂叠层/阻抗确认、真实封装/3D、EDA DRC、仿真/实测、热/ESD/EMC——均为 TBD，不声称通过。
