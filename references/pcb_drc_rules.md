# PCB DRC 规则库与自动检查（pcb_drc_rules）

本文件对应 Gate 2、5，把设计要求转成可在 KiCad、Altium Designer 等 EDA 中执行的约束，并区分**制造商硬性能力 `[FAB]`、项目约束 `[PROJ]`、工程建议 `[HEUR]`、器件/标准要求 `[VENDOR]`/`[STD]`**。模板见 `templates/pcb_constraints_template.md`、`templates/pcb_drc_checklist.md`。

> 示例数值（如 0.15 mm 线距、0.5 mm 铜到板边、0.10 mm 阻焊桥）是**示例项目/假设板厂基线**，不是通用能力或标准；必须替换为目标板厂当期能力表与项目约束。安规间距必须按 `high_voltage_safety.md` 与适用标准计算，不能用本表示例值替代。

## 1. 规则分层与执行顺序

| 层 | 含义 | 示例 | 执行方式 |
|---|---|---|---|
| `[FAB]` 硬性制造能力 | 板厂做不出来/良率不可接受 | 最小线宽/间距、最小钻孔/孔环、孔到边、铜到边、阻焊桥、板厚、阻抗能力 | 板厂能力表 → EDA 全局/类规则；CAM/DFM 复核 |
| `[STD]` 标准/安全/协议强制 | 认证/协议/安规必须满足 | 高压 clearances/creepage、隔离带、受控阻抗/差分/长度/眼图、屏蔽/隔离 | 标准查表/协议/器件 → 条件规则/Keepout；安规/认证/合规验证 |
| `[VENDOR]` 器件/连接器/板厂叠层要求 | 器件可靠工作/封装/参考设计 | 连接器 keepout/开槽、晶振/去耦距离、差分对、BGA 扇出、热焊盘、面板开窗 | 器件手册/参考设计 → 封装/Keepout/类规则/人工检查 |
| `[PROJ]` 项目约束 | 项目可靠性/成本/环境/降额 | 线宽降额、铜到边加严、阻抗容差、测试点、器件间距、装配余量 | 项目规范 → 规则/检查清单/评审 |
| `[HEUR]` 工程建议 | 风险提示/最佳实践 | 3W 串扰起点、热回路最小、丝印清晰、返修空间 | 作为评审项/软规则/提示，不冒充强制 |

**原则**：`[FAB]`/`[STD]`/`[VENDOR]`/`[PROJ]` 冲突取更严并记录；`[HEUR]` 不覆盖强制规则；无法自动检查的项（如热回路、参考连续性、接口可达性）必须人工/脚本/仿真检查并留证据。

## 2. 核心规则库（可转换为 KiCad/Altium 约束）

| 规则 ID | 类别 | 检查对象 | 规则/约束定义 | 示例项目基线/值（须替换） | KiCad 实现位置 | Altium 实现位置 | 证据/后果 |
|---|---|---|---|---|---|---|---|
| DRC-01 | `[FAB]` | 所有铜层 | 最小线宽 | 示例外层/内层 0.15 mm；细线按板厂 | Board Setup → Design Rules → Constraints / Net Classes → Track Width；Custom Rules | Design → Rules → Routing → Width | CAM/DRC；低于能力→开路/蚀刻不良 |
| DRC-02 | `[FAB]`/`[PROJ]` | 同层不同网络 | 最小铜间距（含焊盘/走线/铜皮/过孔） | 示例 0.15 mm；高压/安全间距按安规另设 | Constraints → Minimum Clearance；Net Classes；Custom Rules（条件） | Electrical → Clearance（按 Net/Class/Region/Query） | DRC/CAM；短路/蚀刻/耐压 |
| DRC-03 | `[FAB]` | 孔/焊盘/铜 | 孔到孔、孔到铜、焊盘/过孔间距、孔环（Annular Ring） | 示例孔环 ≥0.13 mm、孔到铜 ≥0.25 mm、孔到孔按板厂 | Constraints → Hole Clearance/Hole Size/Annular Ring（按版本）；Footprint 焊盘 | Manufacturing → Hole Size/Hole to Hole/Copper to Hole；Pad/Via 库 | 板厂 DFM/切片；破环/短路/CAF |
| DRC-04 | `[FAB]`/`[PROJ]` | 板边/槽/安装孔 | 铜/走线/过孔到板边与槽边、安装孔 Keepout | 示例铜到板边 ≥0.5 mm（连接器机械脚例外需标注）；槽/孔按结构 | Constraints → Copper to Edge Clearance；Edge.Cuts；Keepout（Rule Area） | Manufacturing → Board Outline Clearance / Copper to Edge；Keepout/Region | DRC/CAM/分板；露铜/裂纹/短路 |
| DRC-05 | `[FAB]`/`[PROJ]` | 丝印/焊盘/开窗 | 丝印到焊盘/开窗/过孔间距、丝印不出板/不压焊盘 | 示例丝印到焊盘 ≥0.15 mm；丝印线宽/高度按板厂 | Constraints → Silk to Solder Mask/Silk to Pad Clearance（按版本）；DFM 插件/规则 | Manufacturing → Silk to Solder Mask/Silk over Pad/Silk to Silk | DRC/DFM/目检；焊接不良/难读 |
| DRC-06 | `[FAB]`/`[VENDOR]` | 阻焊/细间距焊盘 | 最小阻焊桥/开窗/阻焊条（Sliver） | 示例 0.10 mm（按板厂/颜色/铜厚）；BGA/细间距按供应商确认 | Constraints/Board Setup 阻焊相关；Footprint 阻焊开窗；自定义/DFM 工具 | Solder Mask → Min Solder Mask Sliver / Solder Mask Opening | CAM/DFM/X-Ray；桥连/露铜/焊盘蚀刻 |
| DRC-07 | `[VENDOR]`/`[STD]` | 差分对/受控阻抗 | 差分对成员/宽度/间距/目标阻抗/参考层/容差 | 示例 USB 90 Ω±15%（USB2）；其他按接口/叠层；线宽/间距由场求解写入类规则 | Net Classes → Diff Pair +/-、Track Width/Gap；Custom Rules 阻抗/层；Length | Differential Pairs → Differential Pair Definitions/Classes；Routing → Width/Gap/Matched Lengths；Impedance Rule（按版本/扩展） | 场求解/DRC/TDR/阻抗条；眼图/回波差 |
| DRC-08 | `[VENDOR]`/`[STD]` | 等长/时序网络 | 对内/对间/时钟-数据/字节组长度/偏斜（最大/最小/目标） | 按接口/器件手册/叠层/预算；示例 USB2 对内在 mm 级内，SS/DDR 按规范；不设虚假统一值 | Net Classes → Length；Custom Rules（长度/偏斜匹配）；EDA 长度调谐 | Routing → Length / Matched Lengths / Max-Min Length；xSignals | 长度报告/TDR/时序仿真/训练；时序/误码 |
| DRC-09 | `[VENDOR]`/`[STD]` | 高速网络拓扑/过孔/Stub | 点对点无分支/最大过孔数/最大 stub/参考层/换层回流/禁止测试 stub | 按接口协议/控制器；在 CAD 用 Keepout/Net Class/规则+人工检查；stub/回流过孔无法全靠 DRC | Net Class/规则（过孔数/层）；人工/脚本/3D EM/TDR 检查 | Routing Via Style/Allowed Layers/Max Via Count（按版本）；Query/DRC 报告+人工 | TDR/S 参数/布局审查；反射/谐振/眼图差 |
| DRC-10 | `[PROJ]`/`[HEUR]` | 电源/大电流网络 | 按电流/温升/压降设最小线宽/铜皮/过孔数/瓶颈 | 按 `pcb_calculations`+热/压降；示例 VBUS 0.5 A→0.5 mm 1 oz 外层（余量）；3V3 0.07 A→0.4 mm | Net Classes → Track Width/Via Size；Custom Rules 按 NetClass | Routing → Width；Net Class/Query（Net 电流/宽度） | 计算/DRC/压降/温升实测；过热/压降/复位 |
| DRC-11 | `[STD]`/`[PROJ]` | 高压/隔离网络 | 安规电气间隙/爬电距离/隔离带 Keepout/层间/开槽/连接器/散热器 | **按 IEC 60664-1/产品标准计算查表（非固定值）**；示例占位待安规确认；隔离带内无铜/过孔/走线 | Net Class HV + Custom Rules（Clearance/Creepage 按条件）；Rule Area/Keepout（全层）；Edge/槽 | Electrical → Clearance（HV/隔离 Query）；Keepout/Region；Net Class | 安规分析/DRC/耐压/实测；击穿/电击/认证失败 |
| DRC-12 | `[VENDOR]`/`[PROJ]` | 网络表/连接性 | 未连接网络（Unrouted）、短路/网络名错误/重复网络、DNP/NC 处理、Schematic-PCB 一致性 | 所有未连接项必须有解释（DNP/NC/测试点/故意）；网络表/ERC/ECO 同步 | DRC → Unconnected Items/Shorting Items/Different Nets；Update PCB from Schematic；ERC | Electrical → Un-Routed Net/Short-Circuit/Modified Net；Compare/ECO/Project Options | DRC 报告+ERC/ECO；漏连/错连/功能失效 |
| DRC-13 | `[PROJ]`/`[HEUR]` | 参考平面/覆铜 | 平面分割/跨分割/孤岛/窄颈/死铜/铜皮连接/热焊盘 | 删除孤铜/细长铜；高速参考不跨分割；规则/人工/脚本检查连通性/孤岛/热焊盘 | Zone/填充设置（Remove Islands/最小面积/连接）；DRC；人工/脚本网络连通 | Polygon Pour（Remove Islands/Neck Width/Min Area）；Plane/DRC；人工 | 平面/回流检查+仿真；回流/天线/EMI |
| DRC-14 | `[PROJ]`/`[VENDOR]` | 丝印/装配/机械 | 丝印重叠/位号遮挡、封装/3D 错误、装配冲突、连接器/外壳/插拔/器件间距/安装孔干涉 | 3D/ courtyard 间距按组装厂/项目；连接器插拔包络/外壳开窗；所有器件/安装孔/连接器无碰撞 | Footprint Courtyard/3D 模型；DRC 重叠/ courtyard；3D 查看器/STEP | Component Clearance（Courtyard/3D Body）；Component to Component/Board Outline；3D/装配 | 3D 干涉报告/装配试装；装不进/插拔/维修/短路 |
| DRC-15 | `[PROJ]`/`[FAB]` | 拼板/工艺边/V-Cut/邮票孔 | 拼板/工艺边/定位孔/光学点/分板应力禁布 | 按板厂/组装厂；分板线/邮票孔 Keepout（易碎器件）；连接器/测试点不在分板/夹持区 | Rule Area/Keepout；Board Edge/拼板后检查；DFM 工具 | Keepout/Region/Component Clearance；Draftsman/拼板 | 拼板/DFM/分板样件；裂纹/露铜/无法组装 |
| DRC-16 | `[VENDOR]`/`[FAB]` | 封装库/引脚/自建封装 | 封装与原理图引脚映射/焊盘/阻焊/钢网/Paste/丝印/极性/1脚/高度/3D/Courtyard；缺失封装按原厂官方手册/封装图/推荐焊盘创建并记录来源版本；LCSC 编号与 MPN/封装/引脚一致 | 库审核：原厂文档版本/尺寸/引脚映射/1:1/3D/DRC 测试板/首件；LCSC 页面+原厂手册核对；BOM/坐标/装配图一致 | Footprint Editor/库检查/引脚映射/3D/库审核表 | Footprint/Component Library/3D Body/ECO/库版本管理 | 建库/审核记录/首件；错封装/反极性/错脚/使用来源不明封装或未建库即出板 |
| DRC-17 | `[PROJ]`/`[HEUR]` | ESD/保护/滤波/去耦/晶振/热回路等局部布局 | 距离/回路/位置/顺序无法完全自动 DRC | 用自定义规则/Keepout 辅助 + 人工布局审查/仿真/参考设计对照 | 参考 `templates/component_placement_table.md` 与 `pcb_review_checklist.md` | 同左 | 布局审查记录/仿真/实测；去耦/ESD/热回路失效 |

## 3. 规则转换示例（概念/骨架，须按软件版本核对语法）

### 3.1 KiCad 实现思路
- **Board Setup → Design Rules → Constraints**：设置全局最小铜间距、最小线宽、最小孔径/孔环、孔到铜、铜到板边、丝印到阻焊/焊盘等；**Net Classes** 设置各网络类线宽、过孔、间距、差分对线宽/间距、长度等；**Rule Areas/Keepouts** 设置高压隔离带/天线净空/机械禁布（全层）；**Footprint Courtyards/3D** 检查器件/装配干涉。
- **Custom Rules（`.kicad_dru`）** 用于条件规则（如 HV 类对 HV/其他网络间距、特定层/网络类线宽、封装/区域规则）。下面是**逻辑伪代码（非可粘贴语法，具体语法以所用 KiCad 版本官方文档/DRC 规则对话框为准）**：

```
IF  netclass(A) == "HV" OR netclass(B) == "HV":
    clearance >= HV_CLEARANCE_FROM_SAFETY_TABLE
IF  netclass(A) == "USB_DIFF" AND netclass(B) == "USB_DIFF":
    diff_pair_width = w_90ohm ; diff_pair_gap = g_90ohm
IF  in_region("ANTENNA_KEEPOUT"):
    no copper / no vias / no tracks / no components (except antenna feed per vendor)
```

- KiCad 实际落地：Net Class 中设差分对成员、线宽/间距/长度；用 DRC 规则对话框/`.kicad_dru` 写条件；用 Rule Area 做全层 Keepout；用 Custom DRC 报告 + 人工/脚本复核参考平面/孤铜/长度/高压 Keepout。

### 3.2 Altium Designer 实现思路
- **Design → Rules**：Electrical（Clearance/Short-Circuit/Un-Routed Net/Modified Net）、Routing（Width/Routing Via/Diff Pairs/Matched Lengths/Max-Min Length/Via Style）、SMT（Paste Mask/Solder Mask）、Mask（Solder Mask Sliver/Silk to Solder Mask/Silk Over Component）、Manufacturing（Board Outline/Hole/Hole to Hole/Copper to Edge）、Plane（Power Plane Connect/Antipad/Split）；**Net Classes**、**Differential Pair Classes**、**Rooms/xSignals** 按区域/网络分组；用 Query Builder/Query Language 写条件（如 `InNetClass('HV')`、`WithinRoom('HV_ZONE')`、`IsPad` 等按版本/文档），启用 Online/ Batch DRC 并导出报告。
- 差分对/等长用 Differential Pairs Editor + Matched Lengths/Max-Min Length+xSignals；阻抗可用规则/叠层阻抗计算/扩展工具（按版本）；高压/天线用 Keepout/Region 全层禁布；3D/Component Clearance 检查装配干涉。

### 3.3 不能只靠 DRC 的项目（必须人工/脚本/仿真）
- 参考平面连续性/回流路径/换层回流/跨分割；热回路最小/去耦回路/ESD 保护顺序；天线全层净空与外壳/电池/金属件；连接器插拔/线缆弯曲/手指/工具空间；高压 clearances/creepage 的真实安规查表/槽/涂层/污染/海拔；阻抗/损耗/串扰/端接/眼图/时序；热/PDN；丝印可读/装配/返修；BOM/坐标/文件版本一致性；封装库真实引脚/焊盘/3D；立创商城选型/库存/替代/LCSC 编号与 MPN/封装/引脚一致性；缺失封装官方手册建库与 1:1/3D/首件审核。
- 这些项进入 `templates/pcb_drc_checklist.md`、`templates/pcb_design_review_template.md` 与仿真/测试计划，有证据/签核。

## 4. DRC 分类、豁免与签核规则

### 4.1 严重度
- **Blocker/Error**：未连接/短路/网络错误；制造硬限违规；安规间距/隔离带违规；受控阻抗/差分/等长硬约束未设/不达标；参考平面关键断裂；连接器/器件装配干涉；天线净空/高压隔离被占；封装/极性/引脚错误。**必须关闭或停止发布。**
- **Major**：去耦/ESD/保护/热回路/晶振/反馈/采样布局偏离参考；丝印压焊盘/关键标识缺失；测试点不可达；铜孤岛/窄颈；热/PDN 未验证；丝印/阻焊/钢网风险。**需整改或书面风险接受（负责人/证据）。**
- **Minor**：可读性/位号位置/非关键丝印/整齐度/冗余过孔/非关键 DRC 警告。**评估后关闭/豁免。**
- **Info**：提示/待确认/非问题。

### 4.2 豁免/例外（必须记录，不可静默忽略）
- 允许的例外示例：连接器机械/屏蔽焊盘贴边（连接器图纸+板厂确认）；天线净空区（按厂商允许的馈点/地）；故意 NC/DNP/测试点 stub（低速/经评估）；高压槽/隔离器件跨隔离带；散热/大电流焊盘直接连接（参考设计/工艺）。
- 豁免记录字段：规则 ID/位置/原因/依据（手册/标准/板厂/项目）/风险/替代验证/批准人/日期；不得用“Waive 全部 DRC”/关闭检查替代逐项评审。
- 变更后重新运行 DRC/检查，防止旧豁免失效。

## 5. DRC 执行与签核流程（Gate 5）

1. **规则建库**：板厂能力/叠层/阻抗→全局/Net Class/Custom Rules/Rule Areas；项目/器件/安规规则；与约束表一致；版本记录。
2. **阶段性 DRC**：布局后（装配/keepout/机械/初步间距）、布线中、覆铜后、出包前；检查未连接/短路/间距/线宽/孔径/丝印/阻焊/孤铜/长度/差分。
3. **自动 + 人工**：DRC 清零/解释；人工检查参考/回流/热回路/去耦/ESD/接口/天线/安规/热/3D/丝印/可测；脚本可检查网络表/长度/BOM/封装/文件版本。
4. **输出报告**：规则配置/统计/未关闭项/豁免/严重度/整改/证据；链接到 `templates/pcb_drc_checklist.md`、`templates/pcb_design_review_template.md`。
5. **签核**：硬件/PCB/结构/安规/EMC/制造/测试按职责签核；Blocker 清零；Major 整改或书面接受；文件版本冻结；变更重新走 DRC。

## 6. 示例：示范项目约束（仅说明项目基线，不代表通用）

| 项目 | 示例基线 | 类别 | 说明 |
|---|---|---|---|
| 层数/板厚 | 4 层 / 1.6 mm（待板厂确认） | `[PROJ]`/`[FAB]` | 叠层对称、L2 完整 GND、L3 3V3 局部、L4 地/低速 |
| 最小线宽/间距 | 0.15/0.15 mm | `[FAB]` | 替换为目标板厂能力 |
| 铜到板边 | ≥0.5 mm（连接器机械脚例外） | `[FAB]`/`[PROJ]` | J1 屏蔽固定脚/排针固定焊盘按连接器图纸例外 |
| 孔环/孔到铜/孔距 | 0.13 mm / ≥0.25 mm / 按板厂 | `[FAB]` | 0.3/0.6 mm 过孔、小批量/打样能力 |
| 丝印到焊盘 | ≥0.15 mm（按板厂） | `[FAB]`/`[PROJ]` | 丝印不压焊盘/开窗 |
| 阻焊桥 | ≥0.10 mm（按板厂） | `[FAB]` | SOP-16/0603/0805 焊盘按厂商推荐开窗 |
| USB2 D+/D− | 90 Ω ±15% 差分，对内短/对称，无串联电阻（CH340C 手册）；ESD flow-through；L1 参考 L2 | `[STD]`/`[VENDOR]` | 线宽/间距由板厂叠层场求解填入；待打样阻抗条确认 |
| VBUS/5V_FUSED | ≥0.5 mm 1 oz 外层（0.5 A 熔断额定、全板 ≤100 mA 预算；压降/温升校核） | `[PROJ]` | 保险丝前/后铜皮/过孔按载流/保护 |
| 3V3 | ≥0.4 mm/局部铜皮（≤70 mA 预算），去耦 C1/C2 100 nF 紧邻 U1 pin16/pin4，C6 1 µF 紧邻 U2 输出 | `[VENDOR]`/`[PROJ]` | AP2112K 稳定电容按手册；EN 接 VIN；NC pin4 悬空 |
| 晶振 | 无（CH340C 内置时钟） | `[VENDOR]` | 不造“晶振布局”；标注内置时钟 |
| 测试点 | TP1 GND/TP2 VBUS_RAW/TP3 5V_FUSED/TP4 3V3，板边可达 | `[PROJ]` | 高速 USB 线上不放长分支测试点 |
| 机械 | 38×16 mm；J1 左边；J2 右边；LED 顶边；H1/H2 M2 NPTH 2.2 mm | `[PROJ]` | 3D/插拔包络/外壳待结构确认 |

## 7. DRC 规则库 Gate 清单

- [ ] 板厂能力/叠层/阻抗/项目/器件/安规规则已转化为 EDA 全局、Net Class、Custom Rules、Keepout/Rule Area；约束表与 EDA 一致。
- [ ] DRC-01~DRC-17 逐项有规则/检查方式/负责人/证据；未自动化的项已列入人工/脚本/仿真检查。
- [ ] 未连接/短路/网络名/ERC/ECO/BOM/封装/极性/坐标/版本一致性已核对。
- [ ] 高压/隔离/天线/机械/装配/插拔/3D/丝印/阻焊/钢网/分板/测试点等非纯 DRC 项已人工/3D 检查。
- [ ] 选型/供电/封装：大部分元件有立创商城可采购 C 编号+厂牌/MPN/精确封装/库存/替代记录（或合理例外）；无编造编号；LCSC 编号与库封装/引脚一致；缺失封装按原厂官方手册/封装图/推荐焊盘创建，来源/版本/引脚映射/1:1/3D/DRC/首件审核记录归档，无来源不明封装。
- [ ] 规则豁免逐项有依据/风险/批准人；无“一键忽略全部”或静默豁免。
- [ ] DRC 报告、豁免清单、整改记录、仿真/测试证据归档；Blocker 清零；Major 关闭/书面接受；变更后复跑。
