[English](./README.md) | 简体中文

# SwiftScholar（文枢学术）Agent Skills

心尺科技（Psychoscales）旗下 **文枢学术（SwiftScholar）** 系列科研 CLI 套件的官方 Agent Skills 仓库。

本仓库面向 Claude Code、Codex、Cursor、OpenClaw 及其他兼容 [Agent Skills](https://agentskills.io) 规范的宿主环境，帮助 Agent 可靠调用文枢学术 CLI 工具、解析结构化 JSON 输出、规范处理登录墙与人机验证会话，并在论文阅读与分析中保持对原文事实、图表、公式与表格的严格忠实。

## 安装

### 安装 Skills（`skills.sh`）

安装文枢学术套件中的全部 Skill：

```bash
npx skills add psychoscales/swiftscholar
```

或按需安装单个 Skill：

```bash
npx skills add psychoscales/swiftscholar --skill swiftscholar
npx skills add psychoscales/swiftscholar --skill paper-fetch
```

### 底层 CLI（可选预安装）

Skill 会在本地已安装 `paper-fetch` 时直接调用，未安装时自动通过 `npx --yes @psychoscales/vowbook-paper-fetch` 运行。如需全局安装底层 CLI（要求 Node.js >= 18）：

```bash
npm i -g @psychoscales/vowbook-paper-fetch
paper-fetch --help
```

对应平台（macOS `arm64`/`x64`、Linux `arm64`/`x64`、Windows `arm64`/`x64`）的原生二进制包会通过 `optionalDependencies` 自动安装。

## 包含的 Skill

| Skill | 依赖 CLI | 定位 | 适用场景 |
| --- | --- | --- | --- |
| [`swiftscholar`](./skills/swiftscholar/SKILL.md) | `@psychoscales/vowbook-paper-fetch` | 文枢学术套件级工作流编排（批量抓取、多篇并行子代理、PDF 可读性核验、插图/公式/表格忠实约束） | 单篇或多篇论文的阅读、翻译、摘要、横向对比，或搭配你自定义的精读模板与外部工具使用 |
| [`paper-fetch`](./skills/paper-fetch/SKILL.md) | `@psychoscales/vowbook-paper-fetch` | 原子化 CLI 使用 Skill，覆盖 226+ 已登记学术来源及平台族/DOI 链接的 PDF 与原生插图抓取 | 从链接/DOI 下载论文 PDF 与插图、查询支持的站点（`paper-fetch sources`）、处理验证/登录会话或解析 JSON 状态 |

## 快速上手示例

安装 Skill 后，可直接在对话中向你的 Agent 发送自然语言指令：

- **抓取单篇 arXiv 或期刊链接：**
  > 帮我用 `paper-fetch` 抓取 `https://arxiv.org/abs/1706.03762` 的 PDF 和原生插图到 `~/Documents/papers`，并检查插图是否全部提取成功。
- **批量抓取并并行对比多篇论文：**
  > 抓取这三篇论文（`https://arxiv.org/abs/1512.03385`、`https://arxiv.org/abs/1706.03762`、`https://doi.org/...`），并行阅读后整理一张方法结构与核心指标对比表，保留原文数据精度。
- **遇到登录墙或人机验证：**
  > 帮我获取这篇 IEEE Xplore / ScienceDirect / PMC 论文。如果需要人机验证或机构登录，请打开浏览器等我完成后继续复用已保存的本地文件。
- **搭配自定义模板或外部工具：**
  > 用 `paper-fetch` 把这几篇论文和插图落盘，核对原文表格与公式后，按我的 LaTeX 草稿 / Zotero 文献库 / 自定义阅读模板整理交付。

## 仓库结构与演进说明

```text
swiftscholar/
├── LICENSE
├── README.md
├── README.zh-CN.md
└── skills/
    ├── paper-fetch/
    │   ├── SKILL.md
    │   └── references/
    │       └── output-contract.md
    └── swiftscholar/
        ├── SKILL.md
        └── references/
            └── table-html.md
```

本仓库采用 `skills/` 多 Skill 目录规范组织。随着文枢学术（SwiftScholar）系列更多 CLI 包陆续发布，对应的 Skill 将持续补充到 `skills/` 目录下。

## 许可证

本仓库中的 Agent Skills 与文档采用 [MIT License](./LICENSE) 开源。

底层的 `@psychoscales/vowbook-paper-fetch` 二进制包在 npm 上按其各自包内声明的许可证分发。
