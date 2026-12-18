---
name: pcb-design-engineering
description: 专业 PCB 硬件设计工程工作流——把需求、原理图、器件手册、参考设计和板厂能力转成可审查的器件/接口布局规划、层叠与约束、布线检查、SI/PI/EMC/热/安规/DFM/DFA 审查及生产交付物。Use when the user asks to plan, design, review, debug, constrain, or release a PCB; mentions schematic-to-layout, component placement, connector/interface planning, stackup, decoupling, vias, high-speed/SI/PI, RF, analog/mixed-signal, SMPS, EMC/ESD, thermal, high-voltage safety, DFM/DFA, DRC, Gerber/BOM, KiCad/Altium; or asks any question about PCB 叠层、布局、布线、接口规划、去耦、过孔、高速信号、电源完整性、EMC、热设计、安规间距、制造检查.
---

# PCB Professional Design Engineering Skill

面向真实硬件项目的 PCB 设计工程知识库与执行流程。目标不是“把器件连起来”，而是让 Agent 能回答并证明：**这是什么器件/接口、做什么、连到哪里、为什么放在这里、如何操作、风险是什么、如何检查和验证。**

## 何时使用

- 新板需求分析、层叠与板级规划、原理图到布局的转化。
- 元器件布局规划、连接器/接口规划、机械与外壳约束核对。
- 布线规则、约束表、DRC 规则库、DFM/DFA/DFT 检查。
- 高速数字、射频、模拟/混合信号、开关电源、大电流、高压安全设计。
- SI/PI/EMC/热问题分析、设计评审、生产文件与最终报告审查。
- 用户问“这个器件放哪、这个接口怎么摆、这条线怎么走、这个规则怎么设”等具体问题。

## 第一原则（不可违反）

1. **证据优先**：关键参数以芯片数据手册、厂商参考设计/布局指南、协议规范、板厂叠层与能力表、安规标准实际条款为准；不凭记忆编造引脚、标准编号、条款号、参数或能力。
2. **资料不足先提问**：缺少原理图、器件型号、封装、外壳尺寸、接口用途、供电/环境或制造要求时，先列缺失信息与待确认清单，用“待确认 / TBD”标记；不得猜测接口功能或关键引脚连接。
3. **先布局规划，后布线**：布线前必须产出“器件/接口布局规划表”和接口规划表，并完成关键器件、关键网络、接口可达性与机械干涉审查。
4. **区分规则来源**：每条关键规则标明类别；不得把工程经验写成普遍强制标准。
5. **按需加载**：只读取与当前任务相关的参考文档，不要一次性倾倒全部内容；回答具体问题时给出结论、依据、计算、例外与检查方法，而不是整篇粘贴。
6. **可执行、可检查**：关键规则最低字段必须覆盖：适用条件、来源类别、设计依据（含版本/计算）、推荐范围、例外情况、验证方式、错误后果（为什么、怎么做、如何检查）；审查结论必须给证据、严重度和处置建议。
7. **立创商城（LCSC）优先选型** `[PROJ]`：除项目另有指定 AVL/原厂渠道外，BOM 中**大部分元件优先选择立创商城可采购、有库存、生命周期正常的料号**，记录立创编号（Cxxxx）、厂牌+完整 MPN、精确封装、库存/替代料/核对日期与例外；不得编造 C 编号，必须用立创商城页面+原厂手册核对。
8. **缺失封装按官方手册建库** `[VENDOR]`/`[FAB]`：库中没有可用封装或封装变体不符时，**不得凭名称/照片猜脚位或随便套用第三方封装**；必须参照该型号原厂官方数据手册/封装图/推荐焊盘绘制并校验（详见“封装库与立创商城选型策略”与 `references/assembly_dfa.md`）。

## 规则来源标签与冲突处理

| 标签 | 含义 | 使用要求 |
|---|---|---|
| `[STD]` | 法规/强制标准/协议一致性规范（IPC、IEC、ISO、IEEE、JEDEC、USB-IF、PCI-SIG、HDMI、VESA、MIPI 等） | 写明标准名称与版本/适用区域；只有读到条款才引用条款号；不把 IPC 指南宣称为安规认证依据 |
| `[VENDOR]` | 芯片/连接器/模块/天线/板厂参考设计或数据手册要求 | 写明器件型号与文档版本；引脚、封装、推荐电路以对应型号手册为准 |
| `[FAB]` | PCB 制造商能力、叠层、阻抗与工艺规则 | 必须用目标板厂能力表/叠层确认；示例值不能当成通用能力 |
| `[PROJ]` | 项目自定义约束（预算、环境、结构、降额、成本） | 写明来源、数值与负责人确认 |
| `[HEUR]` | 工程经验值/起点假设 | 必须标注“需仿真/实测/厂商确认”，不写成强制标准 |

冲突优先级：适用法规与安全要求 > 协议/标准强制要求 > 器件厂商要求 > 板厂可制造能力 > 项目约束 > 工程经验值。遇到冲突，记录冲突项、影响和待决策人，不擅自取“宽松值”。

## 可执行工作流（对应 18 步）

每一项都设门禁（Gate），**未通过不得进入下一阶段**；用户只要求局部任务（如只做某接口审查）时，执行对应子集并说明未覆盖范围。

### Gate 0 — 需求与输入收集（步骤 1）
- 收集产品功能、使用环境、供电、功耗、接口/协议、尺寸/安装/外壳、制造/装配/测试/成本要求。
- 列出缺失信息与问题清单；明确“已知 / 假设 / 待确认”。
- 参考：`references/project_requirements.md`、`templates/pcb_stackup_template.md`。
- 产出：需求与约束简报、风险与待确认清单。

### Gate 1 — 原理图、器件与接口识别（步骤 2–4）
- 阅读原理图、BOM、封装库、芯片数据手册和参考设计；结合网络名与引脚定义确认用途，**不得只凭器件名猜测**。
- 逐器件填写 `templates/component_placement_table.md`；逐接口填写 `templates/interface_planning_table.md`，回答功能、对象、方向、是否外接/插拔/现场操作、保护、结构要求与布局理由。
- **选型与封装库前置检查**：核对每个器件/精确封装变体的可得性；大部分元件优先立创商城可采购料号（记录 C 编号、厂牌/MPN、精确封装、库存/替代/例外）；先查项目/官方 EDA 库、立创/EDA 库与原厂参考库，缺失或不可信时按原厂官方手册/封装图绘制并审核（不得用来源不明封装或凭名称猜脚位），产出“选型/可得性/建库”记录。
- 参考：`references/project_requirements.md`、`references/component_placement.md`、`references/interface_planning.md`、`references/connector_mechanical_design.md`、`references/assembly_dfa.md`、`references/manufacturing_dfm.md`。
- 产出：器件/接口布局规划表初稿、选型与封装可得性/建库记录、未确认项清单。

### Gate 2 — 机械、层叠与约束（步骤 5–8）
- 先确认板框、安装孔、连接器位置、外壳开孔、插拔方向与线缆空间；再确认层数、叠层、材料与制造能力。
- 标识高速、模拟、射频、电源、大电流、高压、敏感、发热网络，建立网络类别。
- 制定线宽/线距、阻抗、长度匹配、过孔、安全间距、铜到板边、机械禁布等约束。
- 参考：`references/project_requirements.md`、`references/pcb_fundamentals.md`、`references/routing_rules.md`、`references/high_voltage_safety.md`、`references/pcb_drc_rules.md`、`references/pcb_calculations.md`。
- 产出：机械约束摘要、叠层表、网络类别表、完整约束表（模板 `pcb_constraints_template.md`、`pcb_stackup_template.md`）。

### Gate 3 — 布局与布局审查（步骤 9–12，布线前强制）
1. 先放连接器、机械受限器件、天线、散热器、安装孔与结构件。
2. 再放主控、存储器、电源转换、时钟、模拟与射频模块。
3. 再放去耦/旁路/滤波电容、匹配网络、保护器件、测试点。
4. 完成功能分区图（标出边界、信号流、功率流、隔离与禁布区）和布局审查：接口可达性、插拔方向、插头碰撞、线缆弯曲、外壳开孔、维修空间、结构干涉、热源/敏感器件相对位置。
- 参考：`references/component_placement.md`、`references/interface_planning.md`、`references/capacitor_decoupling.md`、`references/switching_power_supply.md` 等专题文档。
- 产出：带坐标/边/朝向的布局方案、布局规划表、接口规划表、布线前审查记录（高严重度问题清零或经用户书面接受）。

### Gate 4 — 关键布线与覆铜（步骤 13–14）
- 先布关键高速、时钟、差分、模拟、射频、大电流与开关电源热回路，再布电源与普通信号。
- 检查参考平面连续性、回流路径、回流过孔、差分对称性、串扰间距、电源回路与热回路面积。
- 覆铜后处理孤岛、热焊盘、缝合过孔、铜平衡和板边距离。
- 参考：`references/routing_rules.md`、`references/high_speed_design.md`、`references/high_speed_interfaces.md`、`references/capacitor_decoupling.md`、`references/grounding_and_return_path.md`、`references/power_integrity.md`、`references/signal_integrity.md`、`references/rf_design.md`、`references/analog_mixed_signal.md`、`references/switching_power_supply.md`。

### Gate 5 — DRC、制造、仿真、验证与交付（步骤 15–18）
- 执行 DRC、DFM、DFA、DFT 检查；按项目复杂度完成 SI/PI/EMC/热/安规验证。
- 核对制造文件、装配文件、坐标文件、BOM、版本与变更一致性。
- 输出设计审查报告、风险清单、待确认事项与最终报告。
- 参考：`references/manufacturing_dfm.md`、`references/assembly_dfa.md`、`references/simulation_validation.md`、`references/pcb_review_checklist.md`；模板 `pcb_design_review_template.md`、`pcb_drc_checklist.md`、`pcb_manufacturing_checklist.md`、`pcb_final_report_template.md`。

## 任务路由表（按需读取）

| 用户任务 | 先读这些参考 | 使用模板/脚本 | 必须产出 |
|---|---|---|---|
| 需求分析、板级/层叠规划 | `project_requirements.md`、`pcb_fundamentals.md` | `pcb_stackup_template.md` | 需求简报、层叠方案、待确认清单 |
| 识别器件、解释作用与布局理由 | `component_placement.md`、`interface_planning.md` | `component_placement_table.md` | 逐器件/器件组布局规划表 |
| 立创商城选型、缺失封装建库、封装库审核 | `project_requirements.md`、`assembly_dfa.md`、`manufacturing_dfm.md`、`pcb_drc_rules.md` | `component_placement_table.md`、`pcb_manufacturing_checklist.md` | 选型/可得性表（C 编号/库存/替代/例外）、按官方手册建库与审核记录 |
| 接口规划、连接器与结构 | `interface_planning.md`、`connector_mechanical_design.md` | `interface_planning_table.md` | 接口规划表、板边/开孔/插拔空间审查 |
| 基础布线、线宽/载流/铜皮 | `routing_rules.md`、`grounding_and_return_path.md` | `pcb_calculations.md` + `pcb_calc.py` | 约束值、布线策略与检查结果 |
| 高速 SI、叠层阻抗、端接、拓扑 | `high_speed_design.md`、`signal_integrity.md` | `pcb_constraints_template.md` | 阻抗/长度/拓扑约束与仿真计划 |
| 具体高速接口（USB/HDMI/DP/PCIe/以太网/MIPI/LVDS/CAN/DDR/SPI/I2C…） | `high_speed_interfaces.md` + 对应专题 | `pcb_constraints_template.md` | 协议专项规则与验证表 |
| 去耦/旁路/滤波电容、PDN | `capacitor_decoupling.md`、`power_integrity.md`、`grounding_and_return_path.md` | `pcb_calc.py` | 电容策略、热回路/回流审查 |
| 开关电源、大电流 | `switching_power_supply.md`、`thermal_design.md`、`high_voltage_safety.md` | 计算脚本 | 热回路识别、布局规则、温升/间距检查 |
| 射频/天线 | `rf_design.md`、`high_speed_design.md` | — | 阻抗/净空/匹配/回流/验证方案 |
| 模拟/混合信号 | `analog_mixed_signal.md`、`grounding_and_return_path.md` | — | 敏感节点、屏蔽/Guard Ring/Kelvin 方案 |
| EMC/ESD/浪涌 | `emi_emc_esd.md`、`interface_planning.md`、`grounding_and_return_path.md` | — | 干扰路径、防护拓扑、预兼容测试计划 |
| 热设计 | `thermal_design.md`、`pcb_calculations.md` | `pcb_calc.py` | 功耗/热阻预算、散热与测温计划 |
| 高压与安规 | `high_voltage_safety.md`（必须查适用标准真实表格） | `pcb_constraints_template.md` | 工作电压/污染等级/CTI/绝缘类型评估、间距表与待安规确认项 |
| DFM/DFA/可维修/生产文件 | `manufacturing_dfm.md`、`assembly_dfa.md` | `pcb_drc_checklist.md`、`pcb_manufacturing_checklist.md` | DFM/DFA 检查表、生产文件核对记录 |
| DRC 规则库/约束转换 | `pcb_drc_rules.md`、`pcb_constraints_template.md` | `pcb_drc_checklist.md` | 规则表（FAB/PROJ/HEUR 分层）与验证方式 |
| 公式计算/预算 | `pcb_calculations.md` | `scripts/pcb_calc.py` | 公式、输入、假设、单位、结果、限制与验证 |
| 仿真与测试验证 | `simulation_validation.md`、`signal_integrity.md`、`power_integrity.md` | — | 验证矩阵、激励/通过判据/仪器与夹具计划 |
| 设计评审/故障复盘/案例 | `pcb_review_checklist.md`、`design_failure_cases.md` | `pcb_design_review_template.md`、`pcb_final_report_template.md` | 审查报告、风险清单、纠正措施 |

## 关键输出物的最低字段

**器件/接口布局规划（布线前强制）**

- 器件：位号、名称/型号、封装、关键参数、功能模块、电路作用、输入来源/输出去向、必须靠近、必须远离、风险属性（高频/敏感/发热/大电流/高压/机械受力）、布局区域与坐标/朝向、散热/屏蔽/测试点/维修空间、布局依据（手册/参考设计/规范/约束）、错误放置后果；另记录立创商城料号（Cxxxx）/库存/替代/例外、精确封装、封装来源（现成库/自建+原厂文档版本）与建库审核状态。
- 接口：名称、功能/用途、输入/输出/双向、连接对象（具体设备/线缆/针脚）、是否外接/插拔/现场接线/频繁操作、板边与区域、朝向与插拔方向、插拔/弯折/手指空间、保护电路、外壳开孔/固定/加强、屏蔽/机壳地、丝印/极性/电压标注、防遮挡/防碰撞检查、布局理由、待确认项。

**布局方案**：功能分区图（区域边界、信号流、电源流、隔离/禁布区）、连接器与安装孔位置、关键器件相对位置、热源/敏感器件分布、机械干涉与维修空间检查。

**约束/验证**：每条规则含 规则ID、适用条件、类别（STD/VENDOR/FAB/PROJ/HEUR）、依据/计算、推荐值/范围、例外、验证方式、错误后果。

## 布局与接口的硬性审查点

- 需要用户/线缆/外部设备/现场人员接触的接口（USB、HDMI、网口、电源端子、传感器线、SD 卡、按键、指示灯、排针、天线连接器等），**原则上优先布置在板边/可触及区域**，并结合外壳开孔、插拔方向、线缆弯曲半径、手指与工具空间确定边和位置。
- 板边优先不是绝对规则：高压/安规间距、射频/天线净空、差分对/高速走线、屏蔽、散热、连接器厂商结构要求、板对板对齐优先于“靠板边”；不得为靠边破坏这些约束，必须记录理由。
- 保护器件（TVS/ESD/共模电感/滤波/保险丝）按“先防护后进入内部”的原则靠近接口入口布置，保护回路短、地回流明确；具体拓扑按接口类型与厂商参考设计。
- 对接口功能不明确、目标设备不确定、是否对外开孔未知的，标记“待确认”，不得自行杜撰。

## 封装库与立创商城选型策略（项目默认约束）

### 立创商城（LCSC）优先选型 `[PROJ]`
- 除项目另有指定（客户 AVL、车规/医疗/军工/关键原厂渠道等）外，BOM 中**大部分元件**优先选择立创商城在售、有库存、生命周期正常、可取得数据手册的料号；优先常备/基础库与常用封装（如后续使用嘉立创 SMT，优先基础/常备料并核对供料/贴片费规则）。
- 每个 BOM 行记录：立创编号（Cxxxx）、厂牌+完整 MPN、精确封装、库存/价格/MOQ（核对日期）、替代料/二供、例外原因。**严禁编造 C 编号**；必须以立创商城实时页面+原厂数据手册核对厂牌、MPN、封装、引脚与文档版本；C 编号与 MPN/封装不一致时以原厂手册为准并更换料号。
- 高速/RF/精密/安规/低温漂/特殊封装等关键器件若立创无合适料号、无库存或有生命周期风险，可选其他可靠渠道，但必须记录原因、风险、备选与采购确认；不得用不匹配的“可替代”料号冒充。
- BOM 冻结/下单前复核实时库存、价格、交期、替代料、最小包装、MSL/存储；停产或缺口需提前标注并提供二供。

### 缺失封装建库 `[VENDOR]`/`[FAB]`
- 查库顺序：项目/官方 EDA 库 → 立创商城/EDA 库（如立创 EDA 库）→ 原厂 EVB/参考设计库；任何第三方封装必须核对方框、引脚/焊盘/极性/尺寸/3D 后才可使用，不得“搜到就用”。
- 库中没有可用封装，或现有封装与精确料号封装变体不符时，**必须参照该型号原厂官方数据手册/封装图/推荐焊盘图绘制**；官方无推荐焊盘时，以封装尺寸图 + IPC-7351 方法推导并明确标注假设/TBD，必要时向原厂/FAE 索取或确认；不得凭名称/照片猜脚位、焊盘或极性。
- 建库最低步骤：锁定精确封装变体与料号 → 核对顶视/底视、引脚编号/名称/方向、Pin1/极性、散热焊盘/屏蔽/固定脚/NPTH/定位柱/keepout、尺寸/公差/单位 → 焊盘/阻焊/钢网/Paste/热焊盘（厂商推荐优先）→ 丝印/1脚/极性/装配层/Courtyard/3D → 原理图符号-封装-引脚映射 1:1 核对 → DRC 测试板、1:1 打印、3D 装配、首件确认 → 记录库/来源、原厂文档版本/日期、作者/审核人、假设/TBD。
- 详细流程与案例：`references/assembly_dfa.md`、`references/manufacturing_dfm.md`、`references/pcb_drc_rules.md`、`references/design_failure_cases.md`（FC-33/FC-34）；记录表：`templates/component_placement_table.md`、`templates/pcb_manufacturing_checklist.md`。

## 文件导航

**参考库（`references/`）**

- 基础与规划：[pcb_fundamentals.md](references/pcb_fundamentals.md)、[project_requirements.md](references/project_requirements.md)、[standards_reference.md](references/standards_reference.md)
- 布局与接口：[component_placement.md](references/component_placement.md)、[interface_planning.md](references/interface_planning.md)、[connector_mechanical_design.md](references/connector_mechanical_design.md)
- 布线/高速/过孔：[routing_rules.md](references/routing_rules.md)、[high_speed_design.md](references/high_speed_design.md)、[high_speed_interfaces.md](references/high_speed_interfaces.md)、[via_design.md](references/via_design.md)
- 电容/PI/地/SI：[capacitor_decoupling.md](references/capacitor_decoupling.md)、[power_integrity.md](references/power_integrity.md)、[grounding_and_return_path.md](references/grounding_and_return_path.md)、[signal_integrity.md](references/signal_integrity.md)
- 专题设计：[rf_design.md](references/rf_design.md)、[analog_mixed_signal.md](references/analog_mixed_signal.md)、[switching_power_supply.md](references/switching_power_supply.md)、[emi_emc_esd.md](references/emi_emc_esd.md)、[thermal_design.md](references/thermal_design.md)、[high_voltage_safety.md](references/high_voltage_safety.md)
- 制造/装配/规则/验证：[manufacturing_dfm.md](references/manufacturing_dfm.md)、[assembly_dfa.md](references/assembly_dfa.md)、[pcb_drc_rules.md](references/pcb_drc_rules.md)、[pcb_calculations.md](references/pcb_calculations.md)、[simulation_validation.md](references/simulation_validation.md)
- 审查与案例：[design_failure_cases.md](references/design_failure_cases.md)、[pcb_review_checklist.md](references/pcb_review_checklist.md)

**模板（`templates/`）**

[pcb_design_review_template.md](templates/pcb_design_review_template.md)、[component_placement_table.md](templates/component_placement_table.md)、[interface_planning_table.md](templates/interface_planning_table.md)、[pcb_stackup_template.md](templates/pcb_stackup_template.md)、[pcb_constraints_template.md](templates/pcb_constraints_template.md)、[pcb_drc_checklist.md](templates/pcb_drc_checklist.md)、[pcb_manufacturing_checklist.md](templates/pcb_manufacturing_checklist.md)、[pcb_final_report_template.md](templates/pcb_final_report_template.md)

**示范项目（`examples/usb_c_uart_bridge/`）**

USB-C 转 3.3 V UART 调试器的完整示范：[项目总览](examples/usb_c_uart_bridge/README.md)、[需求与叠层](examples/usb_c_uart_bridge/requirements_and_stackup.md)、[器件布局规划表](examples/usb_c_uart_bridge/component_placement_plan.md)、[接口规划表](examples/usb_c_uart_bridge/interface_planning.md)、[布局/布线与约束](examples/usb_c_uart_bridge/layout_routing_constraints.md)、[审查与最终报告](examples/usb_c_uart_bridge/review_and_final_report.md)、[demo_data.json](examples/usb_c_uart_bridge/demo_data.json)、[bom.csv](examples/usb_c_uart_bridge/bom.csv)、[netlist_pinmap.csv](examples/usb_c_uart_bridge/netlist_pinmap.csv)、[floorplan.svg](examples/usb_c_uart_bridge/floorplan.svg)。用于验证“识别器件→解释接口→合理板边布局→应用规则→审查交付”的完整链路。

**脚本（`scripts/`）**

- [pcb_calc.py](scripts/pcb_calc.py)：线宽/温升（IPC-2221 经验式）、压降、过孔电阻、微带/带状线近似、传播延迟、串扰一阶估算、电容 SRF、PDN 目标、RC/LC 滤波、热阻预算、趋肤深度等规划计算。输出含公式、假设与限制；生产值必须用场求解器/板厂/实测复核。运行 `python scripts/pcb_calc.py --self-test` 自检。
- [check_skill.py](scripts/check_skill.py)：校验文件完整性、SKILL 元数据、链接、未解决占位标记、示范项目数据一致性与关键连接不变量。运行 `python scripts/check_skill.py`。

## 计算与引用的表达要求

- 公式必须写：变量、单位、适用条件/范围、假设、限制、验证方式；不把近似式当精确解。
- 引用标准写“标准名称 + 版本/适用对象”，未核对原文不写条款号；对版本敏感内容注明“以当前有效版本/合同约定为准”。
- 数值给“典型值/推荐起点/必须核对项”时，说明它属于哪类规则；不用“0.1 µF 万能”“3W 万能”“经验间距 2 mm 万能”等口号替代分析。
- 高压/安规、生命支持、汽车、医疗、市电等安全相关设计：明确本 Skill 不签发合规证书；涉及认证必须由合格安规/认证工程师按适用标准与真实环境确认。

## 完成定义（DoD）

在宣称 PCB 设计任务完成前，逐项核对并给出证据：

1. 文件/链接/元数据完整，`check_skill.py` 通过；Skill 主文件可按需导航到全部参考与模板。
2. 每个器件/器件组说明了作用、输入/输出、连接对象、靠近/远离要求、位置/朝向理由和错误后果（非只凭名称猜测）。
3. 每个接口说明了用途、连接对象、方向、外接/插拔/现场操作属性、板边/区域、朝向、保护、结构/开孔、丝印与防碰撞。
4. 需要外接/插拔的接口优先在板边且通过外壳开孔/插拔/线缆干涉检查；例外（高压/射频/天线/结构）有明确理由与风险记录。
5. 高速、过孔、去耦、接地/回流、电源完整性内容覆盖适用项目并给出检查方式。
6. 公式、单位、标准名称/版本、参数来源可靠；未核实的数值标为待确认。
7. 标准、芯片厂商、板厂、经验值、项目约束五类已区分；无规则冲突或冲突已记录并决策。
8. 能基于真实原理图/器件资料产出可审查的布局方案、约束表、DRC/DFM/DFA 结果、风险与待确认清单。
9. 未完成/未提供/无法验证的事项明确列为 TBD，不伪装为已完成。
10. **选型与供货**：BOM 大部分元件有立创商城可采购的 C 编号 + 厂牌/MPN/精确封装/库存/替代记录（或合理例外与备选渠道）；无编造编号，C 编号与原厂 MPN/封装/引脚核对一致。
11. **封装库**：无来源不明封装；缺失封装均按原厂官方手册/封装图/推荐焊盘（或 IPC-7351 + 明示假设）创建，并完成来源/尺寸/脚位/极性/散热盘/固定脚/3D/1:1/DRC/首件审核记录。
