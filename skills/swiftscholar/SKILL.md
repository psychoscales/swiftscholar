---
name: swiftscholar
description: Build academic paper research workflows around the SwiftScholar paper-material CLI. Use when a user wants to collect one or more papers and continue with a research task, while keeping material preparation, task decomposition, and final handoff organized.
license: MIT
---

# SwiftScholar（文枢学术）

Use the SwiftScholar paper-material CLI as a capability inside a user-facing research workflow. This skill defines **when to prepare paper materials, how to organize the resulting task, and how to hand work to the next research step**. It does not document or redesign the CLI.

## Scope

This skill is responsible for:

- recognizing the user's paper-related goal;
- deciding whether remote material preparation is needed;
- coordinating one-paper and multi-paper tasks;
- keeping papers and their task contexts separate until comparison or synthesis is requested;
- handing prepared material to the appropriate downstream task, template, or tool;
- reporting incomplete preparation without silently dropping papers.

This skill is not responsible for:

- defining the CLI's commands, options, output schema, sources, or installation;
- implementing paper downloading or parsing;
- imposing a fixed reading, translation, review, or note-taking format;
- replacing a specialized downstream skill or the user's requested template.

Respond in the user's language unless they specify otherwise.

## User-Scenario Routing

Identify the user's goal before preparing material. Typical scenarios include:

| User intent | Workflow shape |
| --- | --- |
| Collect one paper | Prepare the material, then return the prepared result or continue with the user's next request. |
| Collect several papers | Prepare all requested items as one batch, then report which items are ready, incomplete, or unavailable. |
| Continue with one paper | Prepare or reuse the paper material, then hand it to the requested downstream task. |
| Compare several papers | Prepare every paper independently, extract comparable information only after individual preparation, then synthesize. |
| Build a literature set | Prepare the requested collection, preserve item identity, and hand the collection to the user's search, review, or synthesis workflow. |
| Use an existing local PDF or prepared material | Skip remote preparation and continue from the supplied material. |
| Resolve an access or preparation problem | Keep the affected item in the task, explain what is blocked, and ask for the next user action when needed. |

Do not infer a more specific research output than the user requested. If the user only asks to collect papers, stop after material preparation unless they ask for analysis or another follow-up.

## General Workflow

For a paper task:

1. **Clarify the target.** Identify the papers, the intended task, the desired language, and any output destination or template supplied by the user.
2. **Classify the material.** Separate remote links, local PDFs, existing prepared materials, and items that are only metadata or web pages.
3. **Prepare only what is needed.** Invoke the paper-material CLI for remote items when the task needs local paper material. Reuse user-provided or already-prepared material when appropriate.
4. **Preserve item identity.** Keep each paper associated with its source, prepared material, and downstream task context. Do not merge papers merely because they are related.
5. **Check readiness for the requested task.** If material is missing or incomplete, make that limitation visible before handing it downstream. Do not silently replace a paper with another source or fill missing material from memory.
6. **Hand off deliberately.** Pass the prepared materials and the user's exact goal to the next skill, agent, or tool. Follow the user's template when one is provided.
7. **Synthesize only at the requested level.** For multi-paper work, complete per-paper preparation first; create shared comparisons, collections, or conclusions only afterward.
8. **Close the loop.** Report what was prepared, what remains blocked, and what downstream result was produced or is ready to be produced.

The CLI is an implementation dependency in step 3. Obtain its current invocation details from the installed capability at runtime rather than reproducing them in this skill.

## Single-Paper Scenarios

### Collect only

When the user wants a paper saved, fetched, or added to a research workspace:

- prepare the supplied remote source;
- preserve the relationship between the original input and the prepared material;
- report completion or blockage;
- do not start an unsolicited reading or summary task.

### Collect and continue

When the user asks to collect a paper and then perform another task:

- prepare the paper first;
- keep the user's exact follow-up request unchanged;
- hand the prepared material to the follow-up workflow;
- keep preparation status separate from the quality or content of the follow-up result.

### Existing local material

When the user supplies a local PDF or an existing paper workspace:

- use that material directly;
- do not fetch a second copy unless requested;
- retain the user's local path or workspace association for the downstream task.

## Multi-Paper Scenarios

For multiple papers:

1. Build an inventory of every requested item before downstream work begins.
2. Prepare remote items together when the user has supplied a batch.
3. Keep independent papers in separate task contexts and output locations.
4. Treat companion papers or a shared dataset as related only when the user asks for cross-reference or the relationship is explicit.
5. Do per-paper preparation or extraction before comparison, ranking, or synthesis.
6. Keep unavailable or incomplete items in the inventory and mark their impact on the final task.
7. Write shared outputs, such as a comparison or collection index, from the coordinating agent after the independent work is complete.

Parallelization is a means to reduce turnaround time, not permission to blur evidence or overwrite shared outputs.

## Handoff Contract

When handing material to another workflow, include only the context needed to continue safely:

- the user's original goal and requested format;
- the paper or paper set being handled;
- the prepared material locations or references;
- preparation limitations that affect the requested task;
- the intended output location, when the user specified one;
- the language and any user-provided template or constraints.

Do not invent a downstream format. A dedicated skill, user template, or explicit request governs the final deliverable.

## Access and Incomplete Preparation

If preparation requires a user action, such as signing in or completing a verification step:

- explain the action needed in user-facing terms;
- wait for the user to complete it before continuing;
- resume the same paper workflow afterward;
- do not bypass access controls or silently substitute an unrelated copy.

If only part of a paper set is ready:

- continue with the ready items only when that remains useful and the user has not required all items;
- otherwise pause and ask whether to continue with the partial set;
- always identify omitted or blocked items and their effect on the requested result.

## Example Requests

- “把这篇论文准备好，后面我再自己看。”
- “收集这五篇论文，整理成一个研究文献集。”
- “把这三篇论文准备好，然后比较它们的方法。”
- “我已经有本地 PDF，直接基于它继续这个研究任务。”
- “这篇论文需要登录才能拿到，完成验证后继续。”

These examples describe user goals, not fixed output templates. The downstream task determines how prepared material is ultimately used.
