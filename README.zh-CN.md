[English](./README.md) | 简体中文

# SwiftScholar（文枢学术）Agent Skills

心尺科技（Psychoscales）旗下 **文枢学术（SwiftScholar）** 系列科研 CLI 套件的官方 Agent Skills 仓库。

本仓库面向 Claude Code、Codex、Cursor、OpenClaw 及其他兼容 [Agent Skills](https://agentskills.io) 规范的宿主环境，帮助 Agent 围绕文枢学术的论文材料能力构建用户场景：识别论文任务、准备单篇或多篇材料、组织后续研究步骤，并将材料交给用户指定的下游任务或模板。具体 CLI 的参数、输出和实现由 CLI 项目维护，不在本 Skill 中重复定义。

## 安装

### 安装 Skills（`skills.sh`）

安装文枢学术套件中的全部 Skill：

```bash
npx skills add psychoscales/swiftscholar
```

或按需安装场景编排 Skill：

```bash
npx skills add psychoscales/swiftscholar --skill swiftscholar
```

### CLI 能力

`swiftscholar` Skill 会在需要准备远程论文材料时调用文枢学术论文材料 CLI。CLI 的安装、参数、来源、输出和运行时行为由 CLI 项目维护；使用时以当前安装版本提供的帮助和接口为准。

## 包含的 Skill

| Skill | 依赖 CLI | 定位 | 适用场景 |
| --- | --- | --- | --- |
| [`swiftscholar`](./skills/swiftscholar/SKILL.md) | SwiftScholar 论文材料 CLI | 用户场景编排：识别论文任务、准备单篇或多篇材料、组织任务衔接并交付下游工作流 | 收集论文、准备文献集、为后续研究任务准备单篇或多篇论文材料 |

## 快速上手示例

安装 Skill 后，可直接在对话中向你的 Agent 描述用户目标：

- **准备单篇论文：**
  > 把这篇论文准备好，后面我再自己看。
- **准备文献集：**
  > 收集这五篇论文，整理成一个研究文献集，告诉我哪些材料没有准备成功。
- **准备后继续研究：**
  > 把这三篇论文准备好，然后交给后续任务比较它们的方法和实验。
- **使用本地材料：**
  > 我已经有本地 PDF，直接基于它继续这个研究任务。
- **处理中断：**
  > 这篇论文需要登录才能获取，完成验证后继续原来的任务。

## 仓库结构与演进说明

```text
swiftscholar/
├── LICENSE
├── README.md
├── README.zh-CN.md
└── skills/
    └── swiftscholar/
        └── SKILL.md
```

本仓库采用 `skills/` 目录规范组织。当前发布的 `swiftscholar` Skill 聚焦用户场景和论文材料 CLI 的联动，不包含具体论文精读、翻译、审稿或笔记模板。后续如发布独立研究任务 Skill，可在此目录中单独维护。

## 许可证

本仓库中的 Agent Skills 与文档采用 [MIT License](./LICENSE) 开源。

底层的 `@psychoscales/vowbook-paper-fetch` 二进制包在 npm 上按其各自包内声明的许可证分发。
