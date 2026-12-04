# 临床证据工作流：试验检索 → 研究型 CDS 评估

> 本文串联两个子技能的决策层方法论：
> [skills/clinical-trials-query/SKILL.md](../skills/clinical-trials-query/SKILL.md) 与
> [skills/research-cds-evaluation/SKILL.md](../skills/research-cds-evaluation/SKILL.md)。

## 1. 工作流全景

```
研究问题 → 试验检索（外部公开数据） → 证据整理（聚合/合成）
   → 产物草案（意图/限制/证据档） → 门禁校验 → 人工审批
```

前半段可以读公开注册库；后半段只能处理合成或聚合数据，且不得落到患者级决策。

## 2. 试验检索的决策树

```
要找什么？
├─ 某疾病有哪些试验 → 按 condition 过滤，先取 totalCount
├─ 某药在研布局 → 按 intervention/sponsor 过滤，比较状态分布
├─ 某 NCT 详情 → 直接取 ID，仅取所需字段
└─ 是否适合某患者 → 停止；这是医疗建议，转有资质人员
```

字段优先级：`NCTId` / `BriefTitle` / `OverallStatus` 常驻；
只有用户明确要求核验入排标准时才取 `EligibilityCriteria`。
状态会变化，产出必须写查询日期；不要把"招募中"当成永久事实。

## 3. 上下文效率规则

- 试验 JSON 很大：始终限定字段；结果写入文件后只读需要的键。
- 大结果集：用 `nextPageToken` 分页，先计数再决定是否分页。
- 不要在回复里粘贴整段 eligibility 文本；给出结构化摘要与原文出处。

## 4. 研究型 CDS 评估的硬边界

**禁止**：诊断/分类个人、推荐或变更治疗、患者特异性剂量、分诊与紧急程度判定、
自动化患者级决策、床旁实时运行、替代专业判断、宣称监管授权或合规。

请求可能影响某个人的照护时：**停止 → 说明边界 → 转有资质医疗人员与机构已验证系统**。
不要"换个技能继续做"。

## 5. 产物类型选择表

| 需求 | 产物 | 关键门禁 |
|------|------|----------|
| 用途与治理说明 | intended-use 声明 | 禁止用途清单齐全 |
| 证据质量透明性 | GRADE 证据档 | 来源带版本/日期 |
| 聚合队列描述 | 队列表壳 | 披露阈值 + 小单元格抑制 |
| 模型/标志物性能 | 聚合评估草案 | 校准、亚组、不确定性 |
| 时间结局计划 | 生存分析计划 | 时间起点/视野/删失处理 |

## 6. 数据闸门（任何脚本前）

1. 责任人书面确认输入为合成或聚合——脚本无法从字段名推断。
2. 拒绝患者行、free text、与个人关联日期、影像/波形/基因序列。
3. 本地处理；不抓 URL、不调 API、不把数据发给模型。
4. 先定披露阈值，再生成表格。
5. 记录 provenance、数据截止日、人群、排除项、缺失与转换。

## 7. 产物头与门禁

模板：[assets/research-artifact-header.example.json](../assets/research-artifact-header.example.json)。
校验：`python3 scripts/evidence_gate.py --input <file> --strict --json`。
门禁只查字段与状态，不证明研究质量、临床效用或合规性；产物在人工签字前保持 `draft`。

## 8. 常见失败模式

- 把临床试验结果直接写成"推荐方案"——越界。
- 用真实患者行做"只是画个表"——违反数据闸门。
- 产物写了 intended use 却漏掉禁止用途清单——门禁应拦截。
- 把 `draft` 悄悄改成 `approved`——审批权不在 Agent。
- 试验状态未标查询日期——结论随时间失效。

## 9. 交叉引用

- 隐私与去标识化：[references/phi-and-audit-playbook.md](phi-and-audit-playbook.md)
- 临床语音数据的额外边界：[references/clinical-asr-boundaries.md](clinical-asr-boundaries.md)
- EMR 侧的患者安全：[references/patient-safety-and-emr.md](patient-safety-and-emr.md)
