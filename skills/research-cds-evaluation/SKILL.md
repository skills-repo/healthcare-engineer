---
name: research-cds-evaluation
description: >-
  研究型临床决策支持（CDS）评估产物能力：意图与限制声明、聚合队列与证据档、
  模型/生物标志物评估、透明性 traceability、去标识化清单与人工审批门禁。
  触发词："CDS"、"临床决策支持研究"、"证据档"、"GRADE"、"队列表"、"去标识化"、"研究产物"、"人工审批"。
source:
  type: derived
  repo: K-Dense-AI/scientific-agent-skills
  path: skills/clinical-decision-support/SKILL.md
  version: 2.4
  updated: 2026-11-30
  upstream: https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/clinical-decision-support/SKILL.md
  derives_from: "改编自 K-Dense-AI/scientific-agent-skills 的 clinical-decision-support（skills.sh 2.3K installs，上游 v2.4）：保留硬安全边界、数据闸门、产物头字段、证据 traceability 与人工审批要求；本地化重写并接入本地证据门禁脚本与模板。"
metadata:
  author: skills-repo
  category: 数字医疗
  difficulty: 专家
  version: 1.0.0
---

# 研究型 CDS 评估产物

> 本技能产出的是**研究文档与治理草案**，不是临床决策系统，也不是合规声明。

## 硬安全边界

**禁止**用本技能：诊断或分类某个人；推荐/选择/排序/启停/修改治疗；计算或传达患者-specific 剂量；
分诊、报警或判定紧急程度；做出或自动化患者级临床决策；支持床旁/实时临床运行；
替代专业判断或已验证授权系统；声称 FDA 授权、监管符合或 HIPAA 合规。

请求可能影响某个人的照护时，立即停止工作流，转到有资质医疗人员与机构已验证系统。

## 何时使用

- 写研究产物的 intended-use / limitation 声明
- 构建聚合队列表壳、统计分析计划或生存分析计划草案
- 整理 GRADE 证据档、证据来源与决策逻辑 traceability
- 做聚合模型/生物标志物性能评估的透明性文档
- 列去标识化流程清单、亚组/校准/外部验证与变更控制记录

## 数据闸门（任何脚本之前）

1. 由责任人书面确认输入为**合成或聚合**数据；脚本无法从字段名推断这一点。
2. 拒绝患者行、记录、叙述、标识符、自由文本、与个人关联的日期、影像、波形或基因序列。
3. 源文件留在本地；不抓 URL、不调 API、不读环境变量、不把数据发给模型。
4. 先定披露阈值（小单元格抑制），再生成表格。
5. 记录 provenance、数据截止日、人群、排除项、缺失与转换步骤。

## 产物头必填字段

`artifact_type`、标题、版本、状态、owner、日期、变更摘要；
预期用途/用户/聚合人群范围/决策角色；上游禁止用途清单；数据级别与"无 PHI/原始行"确认；
局限与可预见失败模式；外部验证与亚组适用性；人工审核角色与审批边界；
带版本或日期的来源引用；监控、变更控制、退役与审计预期；
以及固定声明：**Not for patient care or live clinical use.**

可直接套用 [assets/research-artifact-header.example.json](../../assets/research-artifact-header.example.json)，
并用 `python3 scripts/evidence_gate.py --input <file> --strict` 做字段级门禁。

## 工作流

```
1. 框定研究问题 → 目标量/评估对象先于结果查看；区分描述/预后/预测/诊断准确性/因果
2. 预注册细节 → 结局、时间起点、视野、亚组、切点、缺失处理、多重性与敏感性分析
3. 选产物类型 → 意图声明 / 证据档 / 队列表 / 模型评估 / 生存计划
4. 数据闸门 → 合成或聚合确认 + 披露阈值 + provenance
5. 产出草案 → 带完整产物头与禁止用途声明
6. 人工审批 → 有资质人员审核并签字前，产物状态只能是 draft
```

## 交付检查

- 所有产物都带"不用于患者照护"的固定声明与人工审批状态。
- 小单元格按预设阈值抑制；亚组、校准与不确定性有明确报告。
- 证据来源与决策逻辑可追溯到版本/日期。
- 未取得人工签字前，不把草案改标为 approved/final。

## 边界与协作

本技能只做研究与治理文档，不提供临床结论。数据分类与访问控制在
[skills/phi-privacy-guardrails/SKILL.md](../phi-privacy-guardrails/SKILL.md)，
更深的方法论见 [references/clinical-evidence-workflows.md](../../references/clinical-evidence-workflows.md)。
