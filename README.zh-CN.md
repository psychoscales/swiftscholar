[English](./README.md) | 简体中文

# SwiftScholar（文枢学术）Agent Skills

心尺科技（[Psychoscales](https://www.psychoscales.com/zh)）旗下 **[文枢学术（SwiftScholar）](https://www.psychoscales.com/zh/swiftscholar)** 系列科研工作流的官方 Agent Skills 套件（查看 [Vowbook 工具集](https://www.psychoscales.com/zh/vowbook)）。

面向 Claude Code、Codex、Cursor、OpenClaw 及其他兼容 [Agent Skills](https://agentskills.io) 规范的宿主环境，围绕高频科研与备考场景拆分出 **7 个自包含 Skill**，搭配文枢学术配套 CLI 工具，采用**三层渐进式披露**并原生支持**批量 Subagent 并行编排**。

## 核心设计原则

1. **三层渐进式披露（L1 / L2 / L3）**：
   - **L1（Frontmatter 元数据）**：精炼中英文触发词 + 明确的非本职边界，避免多 Skill 路由冲突。
   - **L2（`SKILL.md`，严格 ≤ 150 行）**：仅放意图决策树、配套 CLI 依赖与安装指引、主流程和单写者红线，不把长模板塞进常驻上下文。
   - **L3（`prompts/`、`templates/`、`references/`）**：批量 Subagent 任务提示词模板、输出骨架、学术忠实红线与交付清单，命中分支时由主代理或隔离后的子代理按需读取。
2. **显式 CLI 导流 + 运行时 `--help` 自发现**：
   - 每个 Skill 均明确列出所需的配套 CLI、功能简介与简单安装/获取方式，同时在 `skills/` 内**不硬编码**任何 CLI 参数标志、子命令、JSON 输出结构或 Zotero 后端实现；Agent 统一在运行时先查看本地 CLI 的 `--help`。
3. **单 Skill 独立可安装**：
   - 公共规则统一在 `_shared/references/` 维护，并通过校验脚本同步进各自 Skill 的 `references/`，确保通过 `--skill <name>` 单独安装任意一个 Skill 时也不存在断链。

## 安装（`skills.sh`）

安装全套文枢学术 Skills：

```bash
npx skills add psychoscales/swiftscholar
```

或按需单独安装某一个场景 Skill：

```bash
npx skills add psychoscales/swiftscholar --skill swiftscholar
npx skills add psychoscales/swiftscholar --skill swiftscholar-read
npx skills add psychoscales/swiftscholar --skill swiftscholar-zotero
npx skills add psychoscales/swiftscholar --skill swiftscholar-compare
npx skills add psychoscales/swiftscholar --skill swiftscholar-digest
npx skills add psychoscales/swiftscholar --skill swiftscholar-migrate
npx skills add psychoscales/swiftscholar --skill swiftscholar-exam
```

## 配套 CLI 工具与快速安装

通过 npm 安装文枢学术 CLI 工具（`optionalDependencies` 会按系统与架构自动安装 macOS / Linux / Windows 的 `arm64` 与 `x64` 二进制）：

```bash
npm install -g @psychoscales/vowbook-paper-fetch
npm install -g @psychoscales/vowbook-rss
npm install -g @psychoscales/vowbook-practice
# 若国内镜像源（如 npmmirror）暂未同步返回 404，可指定官方源安装：
# npm install -g @psychoscales/vowbook-paper-fetch --registry=https://registry.npmjs.org
# 验证安装并查看可用命令与参数：
vowbook-paper-fetch --help
```

也可以通过 `npx` 临时体验，建议加上 `@latest` 避免命中旧缓存：`npx --yes @psychoscales/vowbook-paper-fetch@latest --help`（镜像源 404 时同样加 `--registry=https://registry.npmjs.org`）。

已安装的 CLI 每天会检查一次 npm 新版本，发现新版时通过 `stderr` 的 `VOWBOOK_INTERACTION` `update_available` 提示用户手动升级，不会在运行途中静默自升级。

### 文枢学术 CLI 家族

| CLI | 核心能力简介 | 安装 / 获取方式 | 产品主页与文档 |
| --- | --- | --- | --- |
| **`vowbook-paper-fetch`**<br>*（论文获取）* | 给它论文链接或 DOI，从 **226+ 学术来源**（arXiv、Nature、IEEE Xplore、ScienceDirect、PubMed、ACM DL、Springer、CNKI 等）下载本地 PDF 与原文插图；遇到登录或验证墙时打开本地浏览器等你登录一次并长期复用会话 | `npm install -g @psychoscales/vowbook-paper-fetch` | [产品页](https://www.psychoscales.com/zh/vowbook/paper-fetch) · [npm](https://www.npmjs.com/package/@psychoscales/vowbook-paper-fetch) |
| **`vowbook-rss`**<br>*（论文订阅）* | 订阅期刊与预印本（arXiv、Nature 等），每次只拉取新发表的未读论文条目交给 Agent 初筛，控制全文下载成本 | `npm install -g @psychoscales/vowbook-rss` | [产品页](https://www.psychoscales.com/zh/vowbook/rss) · [npm](https://www.npmjs.com/package/@psychoscales/vowbook-rss) |
| **`vowbook-practice`**<br>*（练习）* | 根据讲义或精读笔记自动出题，在本地浏览器打开交互式选择题练习并保留答题历史*（搭配 `swiftscholar-exam` 使用，其余 6 个文献 Skill 不强制依赖）* | `npm install -g @psychoscales/vowbook-practice` | [产品页](https://www.psychoscales.com/zh/vowbook/practice) · [npm](https://www.npmjs.com/package/@psychoscales/vowbook-practice) |

更多说明请访问[文枢学术 SwiftScholar 官网](https://www.psychoscales.com/zh/swiftscholar)与 [Vowbook 工具集](https://www.psychoscales.com/zh/vowbook)。

> **第三方搭配工具（Zotero）**：`swiftscholar-zotero`、`swiftscholar-compare` 与 `swiftscholar-migrate` 可搭配你本地已安装的任意 **Zotero CLI 或 MCP Server** 使用（运行时通过 `--help` 或工具 Schema 自动识别）。Zotero 为其所有者的商标，与心尺科技无关联。

## 包含的 Skills

| Skill | 核心场景定位 | 配套 CLI | 关键能力与模板 |
| --- | --- | --- | --- |
| [`swiftscholar`](./skills/swiftscholar/SKILL.md) | 总编排 Hub 与批量备料 | `vowbook-paper-fetch`*（远程链接/DOI 必需）*，可选 `vowbook-rss` | 场景路由表、单篇/批量备料与可读性预检、登录验证中断恢复、通用 Subagent 派发与紧凑回报契约 |
| [`swiftscholar-read`](./skills/swiftscholar-read/SKILL.md) | 单篇/批量精读与本地课题归档 | `vowbook-paper-fetch`*（本地 PDF 可选；链接/DOI 必需）* | 七章深度精读、一页纸速览卡、按需局部原文/双语/公式核对、课题目录落盘、批量 Subagent 提示词模板 |
| [`swiftscholar-zotero`](./skills/swiftscholar-zotero/SKILL.md) | 双向 Zotero 精读流 | `vowbook-paper-fetch`*（链接/DOI/补 PDF）* + 本地 Zotero CLI/MCP | 新文献入库建子笔记 + 存量 Zotero 集合补齐未精读条目；窄栏速览 HTML 模板；子代理隔离生成 + 主代理串行写库 |
| [`swiftscholar-compare`](./skills/swiftscholar-compare/SKILL.md) | 多篇横向对比与组会汇报 | `vowbook-paper-fetch`*（链接/DOI 必需）*，可选 Zotero CLI/MCP | 两阶段「并行单篇抽齐证据 → 主代理综合」；对比矩阵、Related Work 草稿、组会汇报大纲与口径不可直比提醒 |
| [`swiftscholar-digest`](./skills/swiftscholar-digest/SKILL.md) | 追新筛选与 Paper Daily | `vowbook-rss`*（推荐订阅）* + `vowbook-paper-fetch`*（仅 Top K）* | 先按标题/摘要打分初筛，再仅对 Top K 调备料与并行精读的成本控制流水线 |
| [`swiftscholar-migrate`](./skills/swiftscholar-migrate/SKILL.md) | 网页版导出包无损迁移与过渡 | 核心迁移无需额外 CLI；可选 `vowbook-paper-fetch`、`vowbook-rss`、Zotero CLI/MCP | 极速盘点 `aipaper-export-*.zip`、零重跑迁入本地课题库/Zotero，并激活补抓、横向对比与追新工作流 |
| [`swiftscholar-exam`](./skills/swiftscholar-exam/SKILL.md) | 三轮课程备考与考卷级出题 | 可选 `vowbook-practice`、`vowbook-paper-fetch`、`typst` | Stage 0 建档 + 一轮地毯扫盲 / 二轮专题串联 / 三轮题型冲刺；去稻草人 MCQ、全真闭卷 Mock、Typst/PDF 合订本与三关自动化 QA |

## 典型场景示例

- **批量备料与异常排查（`swiftscholar`）**：
  > 把这 5 篇论文准备好，保留对应来源，如果有需要登录验证的论文停下来告诉我。
- **批量精读进本地课题目录 / 局部核对（`swiftscholar-read`）**：
  > 把这 4 篇按七章精读存到我的 `VLA/` 课题文件夹里；或者：只把这篇第 3.2 节公式和 Table 2 做中英双语核对。
- **双向 Zotero 精读工作流（`swiftscholar-zotero`）**：
  > 把这批链接/本地 PDF 导入 Zotero 的 `冷启动` 集合并挂上精读子笔记；或者：扫描我 Zotero 的 `冷启动` 集合，把还没精读的条目全部补上子笔记。
- **课题横向对比与组会汇报（`swiftscholar-compare`）**：
  > 对比我 `world-models/` 目录下这 5 篇论文，输出方法/实验对比矩阵和一份组会汇报大纲。
- **追新筛选与科研日报（`swiftscholar-digest`）**：
  > 帮我扫一遍今天这批候选论文，按「推理/长上下文」相关性打分，只把 Top 3 拉下来精读生成 Paper Daily。
- **迁移网页版导出包（`swiftscholar-migrate`）**：
  > 帮我盘点并迁移这个 `aipaper-export` 导出目录到本地课题库和 Zotero，直接复用已有精读不重跑。
- **三轮课程复习与考卷级出题（`swiftscholar-exam`）**：
  > 基于这门课的课件与往年测验，设计一轮扫盲（讲义+随堂检查+每日一练）、二轮专题串联、三轮题型冲刺复习方案，并按真题标准出题和质检。

## 仓库结构

```text
swiftscholar/
├── LICENSE
├── README.md
├── README.zh-CN.md
├── _shared/
│   └── references/              # 公共权威规则（忠实红线、HTML 表格、术语对照、交付清单）
├── scripts/
│   └── sync-and-validate.py     # 同步共享规则并校验全套 Skill 约束
└── skills/
    ├── swiftscholar/            # 总编排 Hub + 批量协调/Subagent 紧凑回报契约
    ├── swiftscholar-read/       # 精读/速览/局部核对 + 批量子代理模板
    ├── swiftscholar-zotero/     # 双向 Zotero 精读流 + HTML 子笔记模板 + 主代理串行写库规则
    ├── swiftscholar-compare/    # 多篇先抽后合 + 横向对比矩阵 / 组会汇报模板
    ├── swiftscholar-digest/     # 两阶段先筛后拉 + Paper Daily 模板
    ├── swiftscholar-migrate/    # 导出包秒级盘点 + 本地课题库 / Zotero 无损迁移
    └── swiftscholar-exam/       # 三轮课程复习体系、去稻草人出题规范与三关自动化 QA
```

维护校验命令：

```bash
python3 scripts/sync-and-validate.py --sync
```

## 许可证

本仓库中的 Agent Skills 与文档采用 [MIT License](./LICENSE) 开源。

底层各独立 CLI 工具（如 `@psychoscales/vowbook-paper-fetch`、`@psychoscales/vowbook-rss`、`@psychoscales/vowbook-practice`）由[文枢学术 SwiftScholar / 心尺科技](https://www.psychoscales.com/zh/swiftscholar)按各自软件包许可证单独分发与维护。
