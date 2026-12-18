# PCB Professional Design Engineering Skill

> **禁止商用 / Noncommercial use only.** 本仓库全部内容（文档、模板、示例、脚本等）采用 **PolyForm Noncommercial License 1.0.0**（SPDX: `PolyForm-Noncommercial-1.0.0`），仅允许非商业用途；任何商业使用须另行取得版权持有人的书面授权。详见 [LICENSE](LICENSE)。
>
> Copyright (c) 2026 xuanyushen707-max.

面向 AI Agent 的专业级 PCB 设计工程 Skill（`pcb-design-engineering`）：把产品需求、原理图、器件手册、参考设计、板厂能力与安规/协议规范，转成可审查的布局规划、接口规划、层叠/约束、布线检查、仿真验证、DFM/DFA 与设计报告。

## 核心能力

- **可执行工作流**：Gate 0–5 门禁（需求 → 器件/接口识别 → 机械/层叠/约束 → 布局审查 → 关键布线与覆铜 → DRC/DFM/验证/交付），对应 18 步工程流程。
- **器件布局规范**：覆盖 MCU、CPU、FPGA、DDR、Flash、晶振、DC-DC、LDO、ADC、DAC、运放、传感器、RF/天线、MOSFET、IGBT、二极管、采样电阻、去耦/滤波电容、TVS、保险丝、共模电感、连接器、测试点等 25 类；每类写明作用、放置优先级、关键引脚附近器件、避开对象、参考平面、散热/屏蔽、错误后果。
- **接口规划（重点）**：每个接口必须回答 12 问（用途、连接对象、方向、是否外接/插拔/现场操作、板边/区域、朝向、保护、结构/开孔、屏蔽/接地、丝印、防碰撞、依据/后果），含 J1/J2/D1/TP 示范。
- **高速/接口/专题**：USB 2.0/3.x、Type-C、HDMI、DisplayPort、PCIe、Ethernet、RGMII/RMII、MIPI、LVDS、CAN/CAN FD、RS-485、DDR3/4/5、SPI、I2C、UART、SDIO、eMMC、QSPI、JESD204；另含 RF、模拟/混合信号、开关电源、接地/回流、去耦/PDN、EMC/ESD、热设计、高压安规、过孔、DFM/DFA、DRC 规则库。
- **立创商城（LCSC）优先选型**：BOM 大部分元件优先立创商城可采购料号；记录 C 编号、厂牌+MPN、精确封装、库存/替代/例外；严禁编造 C 编号，下单前实时核对。
- **缺失封装按原厂官方手册建库**：没有可用封装或封装变体不符时，按原厂数据手册/封装图/推荐焊盘创建（无推荐焊盘时封装尺寸图+IPC-7351 并明示假设），完成引脚映射 1:1、1:1 打印、3D、DRC 测试板、板厂/组装厂预审与首件审核。
- **可运行工具**：[pcb_calc.py](scripts/pcb_calc.py) 提供 21 项自检计算；[check_skill.py](scripts/check_skill.py) 校验文件、链接、政策覆盖、示范数据与连接不变量。

## 仓库结构

```text
pcb-design-engineering/
├── SKILL.md                 # 主入口、Gate 工作流、任务路由、DoD
├── README.md                # 仓库说明
├── LICENSE                  # PolyForm Noncommercial 1.0.0（禁止商用）
├── references/              # 27 份参考文档
├── templates/               # 8 份规划/审查/制造模板
├── scripts/
│   ├── pcb_calc.py          # 工程计算工具箱（自检 21 项）
│   └── check_skill.py       # 完整性与示范数据校验
└── examples/usb_c_uart_bridge/   # 示范项目：USB-C 转 3.3 V UART 调试器
```

关键文件：[SKILL.md](SKILL.md)、[器件布局规范](references/component_placement.md)、[接口规划规范](references/interface_planning.md)、[连接器/机械设计](references/connector_mechanical_design.md)、[缺失封装建库流程](references/assembly_dfa.md)、[布局规划表模板](templates/component_placement_table.md)、[接口规划表模板](templates/interface_planning_table.md)。

## 快速开始

### 作为 Qoder / Agent Skill 使用

1. 将整个 `pcb-design-engineering` 目录放到 Agent 的 Skill 搜索目录（例如用户级 `~/.qoder-cn/skills/pcb-design-engineering` 或项目级 `.qoder/skills/pcb-design-engineering`）。
2. 执行 `/skills reload` 或重启会话。
3. 使用 `/pcb-design-engineering`，或直接提出 PCB 布局、接口规划、层叠、布线、DRC/DFM、评审等任务。

### 校验

```bash
python scripts/pcb_calc.py --self-test
python scripts/check_skill.py
```

预期：

```text
self-test passed: 21 checks
[summary] references=27 templates=8 ... demo_files=10
RESULT: PASS (0 errors)
```

## 示范项目

[examples/usb_c_uart_bridge/README.md](examples/usb_c_uart_bridge/README.md) 提供 USB-C 转 3.3 V UART 调试器的完整规划示范：25 个位号、19 项 BOM、80 个引脚、23 条连接不变量，含立创候选料号（12/19 项，其余 7 项待选，候选均需实时复核）、封装来源/审核状态、接口 12 问、布局/约束/审查与最终报告，以及 [floorplan.svg](examples/usb_c_uart_bridge/floorplan.svg)。

> 示范状态为 **not fabricated / 未制板、未投板、未实测、未认证**；所有叠层、阻抗、封装、热与料号库存均为规划假设/候选，不可直接用于生产。

## 工程声明

- 本 Skill 提供工程规划、检查与审查方法，不替代芯片原厂数据手册、板厂叠层/能力确认、协议/安规标准原文、场求解器、热/EMC 仿真与样机实测。
- 高压/市电/医疗/汽车/防爆等安全相关设计必须由合格安规工程师与认证机构按适用标准与真实环境确认；本 Skill 不签发合规证书。
- 示例编号（如立创 C 编号）为特定日期检索候选，采购/下单前必须以立创商城实时页面与原厂资料复核。

## License / 使用限制

本仓库以源码可用（source-available）方式发布，**仅限非商业用途，禁止商用**。

- 许可：**PolyForm Noncommercial License 1.0.0**（完整条款见 [LICENSE](LICENSE)；官方说明：<https://polyformproject.org/licenses/noncommercial/1.0.0>）。
- 允许：个人学习/研究/实验/爱好项目，以及非营利组织、教育机构、公共研究机构等符合许可定义的纯非商业用途；可修改与再分发但须保留许可与版权声明。
- 禁止：任何商业用途（包括出售、收费服务、商业产品集成、以商业优势或金钱报酬为目的的使用等）；商业授权须另行取得版权持有人的书面许可。
- 本许可证不是 OSI 认可的开源许可证，因为 OSI 开源定义要求允许商业使用。

---

Short English notice: This repository is source-available under the **PolyForm Noncommercial License 1.0.0**. Commercial use is prohibited; a separate written commercial license from the copyright holder is required.
