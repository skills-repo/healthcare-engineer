---
name: clinical-trials-query
description: >-
  临床试验检索能力：通过 ClinicalTrials.gov API v2 按疾病、药物、地区、状态、分期与申办方检索试验，
  按 NCT ID 取详情，先计数再分页，只用必要字段，核对入排标准并输出紧凑结果。
  触发词："临床试验"、"ClinicalTrials.gov"、"NCT"、"入排标准"、"招募中"、"试验检索"、"sponsor"。
source:
  type: derived
  repo: google-deepmind/science-skills
  path: skills/clinical_trials_database/SKILL.md
  version: 1.0.0
  updated: 2026-11-10
  upstream: https://github.com/google-deepmind/science-skills/blob/main/skills/clinical_trials_database/SKILL.md
  derives_from: "改编自 google-deepmind/science-skills 的 clinical_trials_database（skills.sh 2.8K installs）：保留 API v2 优先、--fields 限字段、--count-total 先计数、分页 token、字段别名与入排标准处理纪律；本地化重写并把 wrapper 纪律转成不依赖上游脚本的查询检查清单。"
metadata:
  author: skills-repo
  category: 数字医疗
  difficulty: 进阶
  version: 1.0.0
---

# 临床试验检索

> 试验记录很大，先把问题缩小到一个字段清单和一个计数，再决定要不要拉全量。

## 何时使用

- 按疾病/药物/地区/状态/分期检索 ClinicalTrials.gov 试验
- 用 NCT ID 取单个试验详情并核对入组/排除标准
- 统计某疾病或某申办方的试验数量与招募状态
- 为研究选题、竞品试验布局或文献对照提供试验清单

## 核心纪律（改编自上游）

1. **先计数，再取数**：先取 `totalCount`，确认结果规模后再决定是否分页拉取。
2. **始终限定字段**：试验 JSON 很大，用字段别名/白名单只取需要的字段。
3. **分页而非硬拉**：大结果集用 `nextPageToken` 逐页取，避免一次塞满上下文。
4. **相信检索过滤器**：仅在用户明确要求核验入排标准时才做二次筛选。
5. **告知数据来源**：使用 ClinicalTrials.gov 数据时，在产出中说明数据源与查询条件。
6. **遵守站点条款**：首次使用按 ClinicalTrials.gov 官方条款核对数据使用要求；不得把试验结果当作医疗建议。

## 常用字段别名

| 用途 | 字段路径 | 别名 |
|------|----------|------|
| 试验 ID | `protocolSection.identificationModule.nctId` | `NCTId` |
| 简述标题 | `protocolSection.identificationModule.briefTitle` | `BriefTitle` |
| 招募状态 | `protocolSection.statusModule.overallStatus` | `OverallStatus` |
| 简述 | `protocolSection.descriptionModule.briefSummary` | `BriefSummary` |
| 干预措施 | `protocolSection.armsInterventionsModule.interventions` | `ArmsInterventionsModule` |
| 入排标准 | `protocolSection.eligibilityModule.eligibilityCriteria` | `EligibilityCriteria` |
| 标准年龄 | `protocolSection.eligibilityModule.stdAges` | `StdAge` |

响应顶层为 `studies[]`、总数 `totalCount`、下一页游标 `nextPageToken`；
`protocolSection` 是方案信息，`resultsSection` 是结果信息，不要混用。

## 推荐流程

```
1. 明确检索意图 → 疾病 / 干预 / 地区 / 状态 / 分期 / 申办方 / 年龄组
2. 构造 API v2 查询 → 使用官方字段过滤，优先稳定字段而非全文关键词
3. 取 totalCount → 结果为 0 时改词或放宽，不直接下"没有试验"结论
4. 取最小字段 → NCTId + BriefTitle + OverallStatus 为默认三件套
5. 需要入排标准时 → 单独取 EligibilityCriteria，逐条对照，不替用户判定适合与否
6. 输出 → 表格列出 ID / 标题 / 状态 / 关键条件，并附查询条件与数据截止日期
```

## 反模式

- 把整个试验 JSON 读出再人工翻找字段（上下文浪费且容易漏结果段）。
- 用户没有要求核验入排标准时私自筛掉"看起来不合适的"试验。
- 用试验信息回答"我该参加哪个试验"——这属于医疗建议，必须转给有资质人员。
- 忽略状态时效：`RECRUITING` 等状态会变化，产出要标注查询时间。

## 边界

本技能做研究检索与结构化整理，不做患者匹配结论、不判断试验质量或疗效。
深入的方法论与字段策略见 [references/clinical-evidence-workflows.md](../../references/clinical-evidence-workflows.md)。
