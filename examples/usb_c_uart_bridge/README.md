# 示范项目：USB-C 转 3.3 V UART 调试器（usb_c_uart_bridge）

> **状态**：`A-demo` 布局前规划/审查示范，**not fabricated / 未制板、未投板、未量产发布、未做实测/认证**。用途是验证 `pcb-design-engineering` Skill 能否完成“识别器件 → 解释接口用途与连接对象 → 合理板边布局 → 应用布线/制造规则 → 审查与报告”的闭环。  
> 所有叠层、阻抗、板厂能力、连接器 MPN/封装、外壳开孔与热阻均为**规划假设**，必须由目标板厂、连接器厂商、结构工程师和实测确认后才能生产。

## 1. 项目一句话

一块 **38 × 16 mm、4 层** 的总线供电 USB-C 受电小板：通过 16P USB-C 座取 5 V，用 PPTC 保险丝与 LDO 产生 3.3 V，用 **WCH CH340C** 把 USB 2.0 Full Speed 转成 3.3 V TTL UART，并用 **ST USBLC6-2SC6** 在 USB 入口做 D+/D−/VBUS ESD 保护；右侧 1×4 2.54 mm 排针引出 GND、3V3（≤45 mA）、TXD、RXD，方便连接目标 MCU 或测试夹具。

## 2. 核心器件与接口（已验证要点）

| 位号 | 器件 | 关键作用/依据 | 布局要点 |
|---|---|---|---|
| J1 | USB Type-C 16P 母座（仅 USB2.0；候选：SHOU HAN TYPE-C 16PIN 2MD(073)，LCSC C2765186，待官方图纸/封装核验） | 外部 USB-C 受电 + USB2 数据；CC1/CC2 **各自** 5.1 kΩ 下拉（Sink Rd） | 板左边缘，插口朝外（-X），U4 紧邻入口 |
| J2 | 1×4 2.54 mm 直排针（THT） | 外部接线/维修 UART：1 GND、2 3V3 输出、3 TXD 输出、4 RXD 输入；**3.3 V TTL ONLY** | 板右边缘，插拔/接线朝右（+X） |
| U1 | WCH CH340C，SOP-16 | USB 2.0 FS ↔ UART；内置时钟，**无晶振**；3.3 V 供电时 VCC 与 V3 均接 3V3；UD+/UD− 不串电阻（按手册） | 核心区；pin16/pin4 就近 100 nF；pin3 10 kΩ 上拉 |
| U2 | Diodes AP2112K-3.3TRG1，SOT-25 | 5 V→3.3 V LDO，600 mA 级；pin1 VIN、2 GND、3 EN、4 NC、5 VOUT | 电源区；C5/C6 1 µF 紧邻，C3 4.7 µF bulk，散热铜 |
| U4 | ST USBLC6-2SC6，SOT-23-6 | USB D+/D−/VBUS ESD 保护，3.5 pF 级低电容；1/6=I/O1、3/4=I/O2、5=VBUS、2=GND | 紧邻 J1，flow-through：D+ 进 1 出 6，D− 进 3 出 4 |
| F1 | PPTC 0.5 A hold / 1 A trip / ≥6 V，0805（型号待采购确认） | VBUS 过流/短路保护 | 电源入口，远离热源 |
| D1 + R4 | 绿色 LED + 1 kΩ，0603 | 3V3 电源指示（约 1.2 mA） | 板顶边可见，不被连接器/线缆遮挡 |
| TP1–TP4 | 1.2 mm 圆形测试焊盘 | GND、VBUS_RAW、5V_FUSED、3V3；**不在 USB 线上放测试 stub** | 板底边一排，探针可达 |
| H1/H2 | M2 NPTH 2.2 mm 安装孔 | 机械固定；2.1 mm 半径禁布 | 右侧 (31.5, 2.8) 与 (31.5, 13.2) |

### 2.1 立创商城选型与缺失封装策略

- **立创商城（LCSC）优先**：本项目按“大部分元件在立创商城可采购”执行；`bom.csv` 已含 `lcsc_part_no` / `lcsc_note` / `footprint_source` / `footprint_status` 列。当前 **12/19 项 BOM** 已记录立创候选编号（2026-12-18 经立创/OSHWHUB BOM 检索交叉核对），其余 J2/F1/D1/R4/C3/C5/C6 需在 BOM 冻结前于立创商城选定并核对实时库存/价格/MOQ/替代料。**候选编号不是下单承诺，严禁编造 C 编号。**
- 候选编号：J1 `C2765186`（SHOU HAN TYPE-C 16PIN 2MD(073)，16P 卧贴母座）、U1 `C84681`（CH340C）、U2 `C51118`（AP2112K-3.3TRG1）、U4 `C7519`（USBLC6-2SC6）、R1/R2 `C23186`（0603 5.1kΩ 1%）、R3 `C25804`（0603 10kΩ 1%）、R5/R6 `C2930077`（0603 22Ω 1%）、C1/C2/C4 `C1591`（0603 100nF，耐压/介质须实时核对并满足 ≥16 V X7R）。下单前逐项复核厂牌/完整 MPN/精确封装/引脚/参数/规格书版本。
- **缺失封装按原厂官方手册建库**：先查 EDA/立创/原厂库；若没有可用封装或封装变体不符，必须按该型号原厂官方数据手册/封装图/推荐焊盘绘制（无推荐焊盘时按封装尺寸图+IPC-7351 并明示假设/TBD），完成引脚映射 1:1、1:1 打印、3D、DRC 测试板、板厂/组装厂预审与首件确认；禁止凭名称/照片猜脚位或直接套用来源不明第三方封装（`references/assembly_dfa.md` §6.5）。J1/U1/U2/U4/连接器等封装当前均为“待核验/待库审核”，示范未声称已完成真实建库或 EDA DRC。
- 选型/封装待确认项合并为 **Q8**（见 §5 与 `requirements_and_stackup.md` §7）。

**数据手册依据（2026-12-18 核对；量产前须再核对官方最新版）**：
- WCH CH340 数据手册 CH340DS1（v3.3 / 2024-01-02 列表）：SOP-16 引脚 1 GND、2 TXD、3 RXD、4 V3、5 UD+、6 UD−、7 NC、8 NC/OUT#、9 CTS#、10 DSR#、11 RI#、12 DCD#、13 DTR#、14 RTS#、15 R232、16 VCC；内置时钟；UD+/UD− 建议不串电阻；3.3 V 供电时 V3 连 VCC。
- ST USBLC6-2 数据手册 DS4260 与产品页：SOT-23-6 引脚 1/6 I/O1、2 GND、3/4 I/O2、5 VBUS；3.5 pF max；flow-through 布局。
- Diodes AP2112K 数据手册：SOT-25 引脚 1 VIN、2 GND、3 EN、4 NC、5 VOUT；1.0 µF 陶瓷输出电容可稳定；600 mA 级 LDO。
- USB 2.0 / USB Type-C 规范：USB 2.0 差分 90 Ω ±15%、单端 45 Ω ±15%；Type-C Sink 的 CC1、CC2 各自 5.1 kΩ 下拉；16P 仅 USB2/供电触点集。
- 未对 J1 具体 MPN/推荐焊盘做厂商封装核对（Q1），这是明确的 TBD，不伪装为已确认。

## 3. 示范文件索引

| 文件 | 内容 |
|---|---|
| [floorplan.svg](floorplan.svg) | 38×16 mm 分区/器件/连接器/安装孔/流向图（规划示意，非生产图） |
| [requirements_and_stackup.md](requirements_and_stackup.md) | 需求、供电/热预算、接口清单、机械、层叠/材料、阻抗计算、决策与问题 |
| [component_placement_plan.md](component_placement_plan.md) | 全部 25 个位号（含 TP/H）的布局规划表：作用、连接、靠近/远离、坐标/朝向、依据、错误后果 |
| [interface_planning.md](interface_planning.md) | J1/J2/D1/TP1–TP4 的 12 问、逐针脚、板边/插拔/保护/结构/丝印/防碰撞与待确认 |
| [layout_routing_constraints.md](layout_routing_constraints.md) | 网络类别/线宽/阻抗/等长/过孔/覆铜约束、DRC 基线、验证计划 |
| [review_and_final_report.md](review_and_final_report.md) | 设计审查发现、风险、TBD、最终报告与 10 项自检 |
| [demo_data.json](demo_data.json) | 机器可读的器件/接口/80 个引脚/23 条不变量 |
| [bom.csv](bom.csv) / [netlist_pinmap.csv](netlist_pinmap.csv) | 19 项 BOM 与 80 行引脚网络表（与 JSON 一致） |

## 4. 工作流证据映射（对应 18 步）

| 步骤 | 示范证据 |
|---|---|
| 1 收集需求 | `requirements_and_stackup.md` §1–3（功能/环境/供电/接口/结构/制造/问题 Q1–Q5） |
| 2 阅读原理图/手册/参考 | `README.md` §2、`demo_data.json.sources`、`netlist_pinmap.csv` |
| 3 逐一识别器件/接口 | `component_placement_plan.md`（全部 25 个位号）、`interface_planning.md`（J1/J2/D1/TP） |
| 4 功能分区图/接口表 | `floorplan.svg`、两张规划表 |
| 5 外接/插拔接口板边 | J1 左边、J2 右边、D1 顶边可观察、TP 底边测试；均有理由/TBD |
| 6 板框/安装/层叠 | 38×16 mm、H1/H2、4 层假设叠层（待板厂确认） |
| 7 识别高速/电源/敏感网络 | `layout_routing_constraints.md` 网络类别表（USB 90 Ω、VBUS 0.5 A 级、3V3、UART、CC） |
| 8 制定约束 | 线宽/间距/差分/等长/过孔/Keepout/热/铜到边表 |
| 9 先布局机械受限件 | 连接器、安装孔、LED、测试点先定位（`component_placement_plan.md`） |
| 10 布局核心/电源 | U1 居中、U4 入口、U2 电源区、去耦就近 |
| 11 去耦/保护/测试点 | C1/C2/C4/C5/C6/C3、U4/F1、TP1–TP4 |
| 12 布局审查 | `review_and_final_report.md` 的布局/接口检查与发现 |
| 13–14 关键网优先/回流检查 | USB 先布、L2 完整 GND、U4 flow-through、无 USB stub；UART 后布 |
| 15 DRC/DFM/DFA/DFT | `layout_routing_constraints.md` §5–6、`review_and_final_report.md` §5–7 |
| 16 仿真/验证 | 计划见 §6；**实际仿真/实测未执行（TBD，不声称通过）** |
| 17 制造/装配/坐标/BOM 一致性 | `bom.csv`、`netlist_pinmap.csv`、`demo_data.json` + `check_skill.py` 机检 |
| 18 报告/风险/待确认 | `review_and_final_report.md`（含 10 项自检与放行条件） |

## 5. 本示范验证了什么 / 未验证什么

**已验证（可复核）**：
- 25 个位号的封装/功能/连接/位置/朝向/依据/错误后果均有记录；无“凭名字猜用途”。
- J1（USB-C 受电）与 J2（UART 服务口）用途、连接对象、方向、外接属性、板边位置、朝向、保护、结构/丝印/防碰撞逐项回答。
- 电源/保护拓扑按已验证引脚：CC1/CC2 独立 5.1 kΩ；U4 1/6 与 3/4 直通；CH340C VCC/V3 接 3V3、无晶振/无 UD 串阻；AP2112K VIN/EN/VOUT/NC 正确。
- 关键引脚不变量 23 条由 `scripts/check_skill.py` 机检（如 USB_DP 仅连接 J1.A6/B6、U4.1/6、U1.5；U2.4 为 NC；U1.7/8/13/14 不接电源/信号等）。
- 线宽/压降/热/阻抗估算使用 `scripts/pcb_calc.py`（21 项自检通过）。
- 选型/封装记录：`bom.csv`/`demo_data.json` 已记录立创候选编号（12/19 项，7 项待立创选型）、LCSC 核对说明、封装来源与“待核验/待库审核”状态；无编造 C 编号，J1 候选 C2765186 仍需原厂尺寸图/推荐焊盘核验，缺失封装按官方手册建库流程已写入策略/模板。
- 外接/可观察/测试接口均在板边；没有高压/射频/天线/结构受限接口被错误套用板边原则（本板无高压/RF；5 V USB SELV）。

**未验证/TBD（不得当作完成）**：
- Q1 J1 具体连接器 MPN/推荐焊盘/板边伸出量/外壳开孔（候选 C2765186 仍需官方图纸/封装/3D 核验）；Q2 16P/24P 与 J2 是否对外壳外露；Q3 LED 导光/开窗；Q4 外壳/螺钉/支架/3D 干涉；Q5 生产测试夹具/测试点开窗；Q6 叠层/阻抗/板厂能力/热实测/ESD/EMC 预扫；Q7 CH340C 批次/最新手册；**Q8 剩余 7 项 BOM 的立创商城选型/实时库存/替代与全部候选 C 编号复核；候选/缺失封装按原厂官方手册建库、1:1/3D/DRC/首件审核。**
- 未做 SI/PI/热/EMC 仿真与样机实测；未做 DRC（无实际 PCB 文件）；未做板厂 DFM/EQ；未完成任何自建封装/库审核；未认证。
- 因此本示范是 **Gate 0–3 规划审查的“有条件通过（带 TBD）”示例**，不是生产发布包。

## 6. 快速自检命令

```bash
python scripts/pcb_calc.py --self-test
python scripts/check_skill.py
```
