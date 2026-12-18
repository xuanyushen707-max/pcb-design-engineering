# 标准与规范参考地图（standards_reference）

本文件用于**定位正确的标准族**、记录版本与适用范围，而不是替代标准原文。严禁编造标准编号、条款号、修订年份或把经验值写成“标准规定”。

## 1. 引用纪律（必须遵守）

1. **先定适用性，再查版本**：确认产品类型、市场/地区、使用环境（商用/工业/医疗/汽车/家电/信息技术设备/测量控制）、供电电压、绝缘类别、污染等级、海拔、冲击/振动/EMC 环境。
2. **只引用已读到的条款**：写“依据 IEC 60664-1（版本 X）第 Z 条”前必须实际查阅原文；未查阅时只写“依据标准名称，具体条款/数值需查当前版本原文确认”。
3. **版本敏感**：标准会改版、过渡、替代（例如 IEC 60950-1 在信息技术/音视频领域已被 IEC 62368-1 替代为主流；其他地区/行业仍有不同要求）。项目合同/认证机构要求优先。
4. **区分“指南”与“强制标准”**：IPC 设计/验收规范多为行业标准/合同引用，不自动等于法规；安规（IEC/UL/EN）才决定市场准入。客户/认证机构可指定特定版本或测试等级。
5. **记录引用元数据**：标准号+版本/年份、条款/表号（若已读）、适用对象、来源（官方/合同/认证机构）、查阅日期、决定/影响；填入 `templates/pcb_constraints_template.md` 或评审报告。
6. **实测/认证签发**：本 Skill 不签发认证证书；安全、医疗、汽车、铁路、防爆等必须由合格工程师/认证机构确认。

## 2. 标准族速查地图

> 下表只列标准名称与适用范围；**不写版本、不写条款**。使用前请核对官方当前有效版本及项目适用性。

### 2.1 PCB 设计、制造与验收（IPC 等）

| 文档名称（族） | 组织 | 主要用途 | 使用注意 |
|---|---|---|---|
| IPC-2221（Generic Standard on Printed Board Design） | IPC | PCB 设计通用原则：层叠、布线、间距、载流、可制造性等 | 设计通用基准；具体工艺能力仍以板厂能力表与合同为准；不代替安规间距标准 |
| IPC-2222（Sectional Design Standard for Rigid Organic Printed Boards） | IPC | 刚性有机 PCB 分规范（厚度、孔、层压、导体等） | 与 IPC-2221 配套；具体数值/等级按合同与当前版本 |
| IPC-2223（Sectional Design Standard for Flexible/Flex-Rigid Printed Boards） | IPC | 柔性/刚柔结合板设计 | 弯曲半径、覆盖膜、补强等需专门工艺评估 |
| IPC-2141（Controlled Impedance Circuit Boards and High-Speed Logic Design） | IPC | 受控阻抗板设计指导 | 含近似公式/设计建议；精确阻抗需场求解器与板厂叠层 |
| IPC-2152（Current-Carrying Capacity in PCB Design） | IPC | 铜导体载流/温升设计方法 | 比简单经验式考虑更多变量；具体应用结合板厂/热仿真/实测 |
| IPC-6012（Qualification and Performance Specification for Rigid Printed Boards） | IPC | 刚性 PCB 资格与性能验收 | 采购/合同需明确 Class 2/3 等等级与验收条款 |
| IPC-A-600（Acceptability of Printed Boards） | IPC | 裸板可接受性判定（目检/验收） | 常用于 PCBA 外观检验，不等同于设计规则 |
| IPC-A-610（Acceptability of Electronic Assemblies） | IPC | 组装件可接受性验收 | Class 等级按产品可靠性/合同选择 |
| J-STD-001（Requirements for Soldered Electrical and Electronic Assemblies） | IPC/JEDEC | 焊接电气电子组件工艺要求 | 与 IPC-A-610 配合；材料/工艺符合性 |
| IPC-7351（Land Pattern Standard 系列） | IPC | SMT 焊盘图形/命名/密度等级 | 焊盘设计结合器件厂商推荐图形与密度等级 |
| IPC-4761（Protection of Printed Board Vias） | IPC | 过孔保护类型（塞孔/盖帽/填孔等）及选择 | 与组装/清洗/返修/高频需求联动（见 `via_design.md`） |
| IPC-4101（Specification for Base Materials for Rigid and Multilayer Printed Boards） | IPC | 刚性/多层板基材规范 | 材料牌号/性能由材料商与板厂确认；不只看“FR-4” |
| IPC-4552（ENIG）、IPC-4553（Immersion Silver）、IPC-4554（Immersion Tin）、IPC-4556（ENEPIG）等 | IPC | 表面处理规范族 | 具体版本号/等级核对官方；高频/细间距/接触/可靠性按下表与供应商数据 |
| IPC-2581（Digital Product Data Exchange） | IPC | CAD-CAM-制造数据交换 | 若使用需确认板厂/EMS 支持与版本 |
| IPC-D-356（Bare Board Test Data Format） | IPC | 裸板测试网表数据 | 与飞针/测试夹具联动 |
| IPC-TM-650（Test Methods Manual） | IPC | 板材/工艺测试方法 | 查具体测试方法编号与版本，不臆造方法号 |
| IPC-7711/7721（Rework, Modification and Repair of Electronic Assemblies） | IPC | 返修/改装/维修工艺 | 返修空间/温度敏感器件/工艺窗口评估 |
| 其他 IPC 过程/DFM/统计过程控制指南 | IPC | DFM/过程能力参考 | 使用前核对官方文档号与版本；不替代具体板厂能力表 |
| IPC-1601（Handling and Storage of Printed Boards） | IPC | 裸板包装/存储/湿度管理 | 与 MSL、烘烤、组装前存储联动 |
| IPC-6013（Flexible Printed Boards） | IPC | 柔性板资格/性能 | 用于柔性/刚柔项目 |

### 2.2 电气安全与绝缘配合（按产品类型选）

| 文档名称（族） | 组织 | 适用对象 | 关键主题 |
|---|---|---|---|
| IEC 60664-1（Insulation coordination for equipment within low-voltage supply systems） | IEC | 低压设备绝缘配合基础 | 工作电压、过电压类别、额定冲击电压、污染等级、材料组别/CTI、电气间隙、爬电距离、海拔修正 |
| IEC 60112 | IEC | 固体绝缘材料耐漏电起痕指数（CTI）测定 | 用于材料组别/CTI 判定；按标准试验条件与供应商材料数据确认 |
| IEC 62368-1 | IEC/EN | 音视频、信息技术与通信设备 | 能量源分类（ES/PS/TS 等）、绝缘、防火、安全防护；很多市场替代旧 IEC 60950-1/60065 |
| IEC 61010-1 | IEC/EN | 测量、控制、实验室设备 | 电击、过压、污染等级、间距、防护 |
| IEC 60335-1 | IEC/EN | 家用及类似用途电器 | 绝缘、泄漏电流、耐压、异常工作、爬电距离 |
| IEC 61558-1（及 -2 系列） | IEC/EN | 变压器、电源装置及类似设备 | 隔离、绝缘、温升、短路/过载 |
| IEC 60601-1（及 -1-2 EMC 等并列标准） | IEC/EN | 医用电气设备 | 患者/操作者防护（MOPP/MOOP）、绝缘、漏电流、EMC；需专业安规/医疗团队 |
| IEC 60204-1 | IEC/EN | 机械电气设备 | 保护接地、急停、电击防护、导线颜色等 |
| UL 60950-1 / UL 62368-1 等 | UL | 北美市场对应安全标准 | 需按目标市场/认证机构要求确认；UL 62368-1 已成主流 |
| IEC 60079 系列（如适用） | IEC | 爆炸性环境设备 | 防爆、爬电/间隙、温度组别；非通用 |
| IEC 62133 系列（如适用） | IEC | 含碱性/其他非酸性电解液蓄电池 | 电池安全；与充电/保护电路联动 |
| IEC 60664-3 / IEC 60664-5 等（如适用） | IEC | 涂层/灌封/小间距等特定绝缘配合 | 需按具体方案评估，不能默认适用 |

**规则 S-01 `[STD]` 安规间距**：不得用固定“经验间距”（如“2 mm”）代替 IEC 60664-1 / 产品标准的表格计算；必须按实际工作电压、瞬态过压、污染等级、材料组别（CTI）、绝缘类型、海拔、涂层/灌封等条件查表并留裕量，由安规工程师复核（见 `high_voltage_safety.md`）。

### 2.3 EMC / ESD / 抗扰度

| 文档名称（族） | 组织 | 适用对象/内容 |
|---|---|---|
| CISPR 32 / EN 55032 | IEC/CISPR/EN | 多媒体设备电磁发射（辐射/传导） |
| CISPR 35 / EN 55035 | IEC/CISPR/EN | 多媒体设备抗扰度 |
| CISPR 25 | CISPR | 车辆/船载接收机保护用发射限值（车载电子常见） |
| CISPR 11 / EN 55011（工业/科学/医疗 RF 设备） | IEC/CISPR/EN | 工业/科学/医疗设备的 RF 发射 |
| IEC 61000-3-2 / -3-3 | IEC | 谐波电流发射/电压波动闪烁（按设备类型/功率适用） |
| IEC 61000-4-2 | IEC | 静电放电抗扰度（ESD，接触/空气放电等级） |
| IEC 61000-4-3 | IEC | 射频电磁场辐射抗扰度 |
| IEC 61000-4-4 | IEC | 电快速瞬变脉冲群（EFT） |
| IEC 61000-4-5 | IEC | 浪涌抗扰度 |
| IEC 61000-4-6 | IEC | 射频场感应的传导骚扰抗扰度 |
| IEC 61000-4-8 | IEC | 工频磁场抗扰度 |
| IEC 61000-4-11 | IEC | 电压暂降/短时中断/电压变化抗扰度 |
| IEC 61000-6-1/-2/-3/-4（通用抗扰/发射） | IEC | 居住/商业/轻工业/工业环境通用 EMC |
| ISO 7637-2（及 ISO 16750-2） | ISO | 道路车辆电源线传导瞬态/电气负荷（车载） |
| ISO 10605 | ISO | 道路车辆 ESD 试验 |
| ISO 11452 系列 | ISO | 道路车辆窄带辐射电磁能抗扰度 |
| FCC Part 15（美国）/ ICES（加拿大）等 | FCC/ISED | 区域发射法规（需按设备类别/市场确认） |

### 2.4 高速接口与协议规范

| 接口 | 规范族/组织 | 需核对内容 |
|---|---|---|
| USB 2.0 | USB 2.0 Specification（USB-IF） | 速率、差分/单端阻抗、眼图/模板、端接、连接器、ESD/浪涌测试参考 |
| USB 3.x | USB 3.2 Specification（USB-IF；亦涉及 USB 3.0/3.1 历史规范） | Gen1/Gen2 速率、差分阻抗目标、插入损耗/回波损耗、共模、连接器与线缆、均衡 |
| USB Type-C | USB Type-C Cable and Connector Specification（USB-IF）；USB Power Delivery（如支持 PD） | 24P/16P/仅 USB2 引脚、CC/VCONN/PD、Rp/Rd、方向、插拔、屏蔽与外壳、PCB 连接器布局 |
| HDMI | HDMI Specification（HDMI Forum/HDMI Licensing，版本按产品需求确认） | TMDS 差分 100 Ω 级、4 对（3 数据+1 时钟）、DDC/CEC/HPD、连接器/ESD、损耗与眼图 |
| DisplayPort / eDP | VESA DisplayPort Standard / eDP Standard | 主通道 100 Ω 级差分、AUX、HPD、链路速率/通道数、AC 耦合（按规范）、连接器 |
| PCIe | PCI Express Base Specification + Card Electromechanical (CEM) / M.2 等（PCI-SIG） | 代际速率、85 Ω/100 Ω 级差分（按规范/形态）、AC 耦合、参考时钟、lane 极性/顺序、损耗预算 |
| Ethernet 10/100/1000BASE-T 及 2.5G/5G/10GBASE-T | IEEE 802.3 / 802.3bz / 802.3an（对应速率） | MDI 差分 100 Ω 级、变压器/共模、Bob Smith/端接、PHY 布局、CT/浪涌隔离 |
| RGMII | RGMII Specification（行业规范，版本 v1.3/v2.0 等）+ PHY/MAC 手册 | 时钟/数据 DDR 时序、内部延迟（RGMII-ID）、偏斜预算、3.3/2.5/1.8 V I/O |
| RMII | RMII Specification（行业规范）+ PHY/MAC 手册 | 50 MHz 参考时钟来源、2-bit 数据、时钟/数据偏斜、走线长度 |
| MIPI CSI-2 / DSI(-2) | MIPI Alliance D-PHY（及对应 CSI-2/DSI 规范） | HS 差分 100 Ω 级、LP 模式、lane 数/速率、长度/偏斜、连接器/ESD、屏蔽 |
| LVDS | TIA/EIA-644（LVDS 电气标准；亦见 IEEE 1596.3 历史相关） | 100 Ω 级差分、点对点、终端 100 Ω（按驱动器/接收器）、共模范围、偏斜 |
| CAN / CAN FD | ISO 11898-1（数据链路/帧）、ISO 11898-2（高速收发器电气）；CAN FD 见 ISO 11898-1:2015 及后续 | 120 Ω 级差分、终端/分裂终端、共模扼流、ESD/浪涌、总线拓扑/支线、共模范围 |
| RS-485 | TIA/EIA-485-A（常用名 TIA-485-A） | 120 Ω 级差分、双端 120 Ω 终端、失效保护偏置、共模范围、隔离/浪涌、半双工 DE/RE |
| DDR3 / DDR4 / DDR5 | JEDEC JESD79-3 / JESD79-4 / JESD79-5 族（按版本确认） + 控制器/DRAM 厂商布局指南 | 拓扑（fly-by/点对点）、阻抗 class、端接/POD/ODT、长度/偏斜、参考平面、去耦、Vref/电源、训练 |
| eMMC | JEDEC JESD84-B51（eMMC 5.1）及后续版本 + 器件/主控手册 | HS200/HS400 时序、DS 数据选通、8-bit 数据、50 Ω 级单端、等长/端接、去耦、上电时序 |
| SDIO / SD | SD Association SD Physical Layer Simplified Specification（及 SDIO 相关规范/主机手册） | 4-bit 数据/时钟/命令、时序模式（SDR/DDR）、I/O 电压、上拉、ESD、走线匹配 |
| QSPI / SPI | 器件（Flash/主控）数据手册 + JEDEC 相关存储器规范（按器件） | 时钟/片选/数据、源端串阻、保持时间、走线长度/负载、上电/复位默认电平、写保护 |
| I2C | NXP I2C-bus Specification and User Manual（UM10204 系列，版本按官方） | 开漏、上拉、总线电容、上升时间、速率模式（Standard/Fast/Fast-mode Plus/HS）、总线恢复/隔离 |
| UART | 通用异步收发器（器件手册；非“单一 PCB 标准”） | 电平（TTL/RS-232/RS-485 不同）、交叉连接、串阻/ESD、流控/下载时序、空闲电平 |
| JESD204B / JESD204C | JEDEC JESD204B / JESD204C | 高速串行 lane 100 Ω 级差分、AC 耦合、SysRef/确定性延迟（Subclass）、8b/10b（B）或 64b/66b（C）、同步/对齐、lane 间偏斜 |

**接口通用规则 S-02 `[STD]`/`[VENDOR]`**：上表阻抗/端接/匹配数值仅为“常见起点”，实际必须按协议版本、器件手册/参考设计、目标叠层和仿真/测试确认；不得把某代接口的数值套到另一代（如 DDR3/4/5、USB 3.x 各代、PCIe 各代/形态）。

### 2.5 可靠性与环境试验（按项目选择）

| 文档名称（族） | 组织 | 用途 |
|---|---|---|
| IEC 60068-2 系列 | IEC | 环境试验（温度、湿热、振动、冲击、盐雾等，按具体试验方法编号） |
| IPC/JEDEC J-STD-020（MSL 分类） | IPC/JEDEC | 非气密固态表面贴装器件湿度敏感等级/回流分类 |
| IPC/JEDEC J-STD-033 | IPC/JEDEC | 湿度敏感器件处理、包装、运输与使用 |
| JESD22 系列 | JEDEC | 器件可靠性试验方法（如温度循环、HAST 等，按子编号） |
| JESD78（Latch-up） | JEDEC | IC 闩锁测试 |
| JESD51 系列 | JEDEC | 封装热测量/模型标准（RθJA/ΨJT 等定义与测试条件） |
| AEC-Q100 / AEC-Q200（如适用） | AEC | 车规 IC/被动器件认证压力测试 |
| ISO 26262 / IEC 61508（如适用） | ISO/IEC | 功能安全（流程/ASIL/SIL 需专业团队） |

## 3. 典型标准/规范冲突与决策示例

| 冲突场景 | 错误做法 | 正确处理 |
|---|---|---|
| 板厂最小间距 0.15 mm，但高压区安规要求 3.0 mm | 按板厂 0.15 mm 或经验 2 mm | 取安规计算/查表值（如 3.0 mm）并叠加制造公差；记录 `[STD]` > `[FAB]` |
| 芯片手册推荐去耦 100 nF，手册参考设计还有 1 µF/10 µF | 只抄 0.1 µF“万能” | 按手册引脚、PDN 目标、电流瞬态与频率范围组合；以手册+PI 仿真确认（`capacitor_decoupling.md`） |
| USB 3.x 各代/不同控制器推荐阻抗不同 | 全部按 90 Ω | 查对应规范版本、控制器手册与板厂叠层，记录目标与容差 |
| 项目成本要求 2 层，但高速总线需要 4 层完整参考平面 | 为了成本牺牲回流 | 用 SI/PI/EMC 风险对比层数成本，由项目决策并记录接受的风险 |
| 连接器厂商要求外壳焊盘延伸至板边，违反板厂铜到板边 0.5 mm | 直接删连接器焊盘或忽略 DRC | 将连接器屏蔽脚列为“器件机械焊盘例外”，核对板厂/连接器图纸并保留其他网络间距 |

## 4. 标准查证记录模板

| 编号 | 标准/文档名称 | 版本/年份 | 适用对象/地区 | 已查阅章节/表 | 结论/用于哪条规则 | 来源/查阅日期 |
|---|---|---|---|---|---|---|
| STD-01 | 例：IEC 60664-1 | 待从官方/合同确认 | 低压设备绝缘配合 | 待查具体表 | 用于高压区 clearance/creepage | 官方/认证机构，日期 |

## 5. 官方/权威来源使用建议

- 标准组织/官方发布渠道优先：IPC、IEC/ISO、IEEE、JEDEC、USB-IF、PCI-SIG、HDMI Forum/HDMI Licensing、VESA、MIPI Alliance、SD Association、TIA、UL、FCC/ISED 等官方网站、正式发布版本或认证机构/客户提供的受控文件。
- 芯片/连接器厂商：以**具体型号**的正式 datasheet、errata、reference design、layout guide、package drawing、assembly drawing 为准；第三方博客/论坛只能作线索，不能作为关键引脚/参数/安规依据。
- 板厂：以目标板厂当期能力表、叠层确认书、工艺说明、阻抗计算文件为准；历史截图/通用模板可能过期。
- 记录查阅日期与版本，避免数月后标准/叠层/能力更新导致不一致。
