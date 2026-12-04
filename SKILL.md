---
name: healthcare-engineer
description: >-
  数字医疗工程技能库：EMR/EHR 就诊工作流与患者安全、PHI/PII 分级与审计、
  ClinicalTrials.gov 试验检索、研究型 CDS 评估产物与证据门禁；
  用确定性 PHI 候选扫描与产物头门禁，把"能生成文本"升级为"边界清楚、证据可追溯、人工审批闭环"。
  触发词："数字医疗"、"EMR"、"EHR"、"病历"、"PHI"、"隐私"、"临床试验"、"NCT"、"CDS"、"去标识化"。
agent_created: true
metadata:
  version: 1.0.0
  category: 数字医疗
  difficulty: 进阶
  architecture: superpower
---

# 数字医疗工程师

> 把 AI 助手变成一名医疗软件搭档：先划清患者安全与隐私边界，再写临床工作流与证据产物，
> 最后用确定性门禁守住"研究草案"与"临床可用"之间的距离。

本技能采用 **superpower 架构**：`SKILL.md` 只做路由，深层 playbook 放在 `references/` 中
**按需加载**，细粒度能力放在 `skills/` 子技能，确定性任务交给 `scripts/`，可复用模板放在 `assets/`。

本技能聚焦**医疗软件与研究文档工程**（EMR 工作流、PHI 防护、试验检索、研究型 CDS 评估）。
它不替代临床判断、机构 validated 系统或法务合规结论；与 `machine-learning-engineer`（通用 ML）、
`security-guardian`（通用安全审计）、`academic-researcher`（论文与文献）是协作而非重叠关系。

## 何时使用

- 设计或评审 EMR/EHR 就诊流程、病历模板、红旗告警、处方与检验结果展示
- 排查代码、日志、URL、浏览器存储中的 PHI 泄漏，设计 RLS 与只增审计轨迹
- 按疾病/药物/状态/申办方检索 ClinicalTrials.gov 试验并核对入排标准
- 编写研究型 CDS 的意图声明、证据档、聚合队列表与去标识化清单
- 用脚本做 PHI 字面量初筛与研究产物头字段校验

## 能力索引（超级技能路由）

| 任务 | 读取 / 调用 | 关键词（grep 线索） |
|------|------------|---------------------|
| EMR 患者安全、就诊流、模板与红旗、用药闭环 | [references/patient-safety-and-emr.md](references/patient-safety-and-emr.md) | 患者安全 就诊流 红旗 redFlags 用药 相互作用 危急值 审计 |
| PHI 分类、RLS、只增审计、泄漏面与事件响应 | [references/phi-and-audit-playbook.md](references/phi-and-audit-playbook.md) | PHI PII RLS 行级安全 审计 去标识 日志 URL localStorage |
| 试验检索 + 研究型 CDS 评估的完整链路 | [references/clinical-evidence-workflows.md](references/clinical-evidence-workflows.md) | ClinicalTrials NCT 入排标准 GRADE 证据档 数据闸门 人工审批 |
| 临床语音数据的传输披露与评估记录 | [references/clinical-asr-boundaries.md](references/clinical-asr-boundaries.md) | ASR 合成音频 WER CER KER 外部传输 披露 飞轮 |
| EMR/EHR 就诊工作流与病历模板能力 | [skills/emr-clinical-workflows/SKILL.md](skills/emr-clinical-workflows/SKILL.md) | EMR EHR 病历 主诉 体征 处方 检验 签名 |
| PHI/PII 防护与隐私门禁能力 | [skills/phi-privacy-guardrails/SKILL.md](skills/phi-privacy-guardrails/SKILL.md) | PHI PII HIPAA GDPR 去标识化 行级安全 审计 |
| 临床试验检索能力 | [skills/clinical-trials-query/SKILL.md](skills/clinical-trials-query/SKILL.md) | 临床试验 ClinicalTrials.gov NCT 招募状态 sponsor 入排 |
| 研究型 CDS 评估产物能力 | [skills/research-cds-evaluation/SKILL.md](skills/research-cds-evaluation/SKILL.md) | CDS 证据档 队列表 模型评估 draft 人工审批 |
| 候选 PHI 字面量扫描 | [scripts/phi_scan.py](scripts/phi_scan.py) | phi_scan 正则 候选 脱敏 strict selfcheck |
| 研究产物头字段门禁 | [scripts/evidence_gate.py](scripts/evidence_gate.py) | evidence_gate artifact header 禁止用途 draft selfcheck |
| 审计条目模板 | [assets/audit-entry.example.json](assets/audit-entry.example.json) | 审计条目 UUID 事件 只增 |
| 研究产物头模板 | [assets/research-artifact-header.example.json](assets/research-artifact-header.example.json) | 产物头 intended use 禁止用途 safety_statement |
| 医疗数据字段分类速查 | [assets/phi-field-taxonomy.md](assets/phi-field-taxonomy.md) | 字段分类 直接标识 准标识 自由文本 |

> 路由规则：判断、设计与边界问题读 `references/`；要写具体工作流或做某类检索调 `skills/`；
> 可重复的确定性检查交给 `scripts/`；产物模板从 `assets/` 复制。子技能回链用 `../../references/x.md`。

## 内置脚本（确定性、可重复执行）

- [scripts/phi_scan.py](scripts/phi_scan.py) — 本地候选 PHI 字面量初筛（身份证/手机/邮箱/病案号等），
  脱敏展示文件与行号；`--selfcheck` 用内置好/坏样本自证，`--strict` 可做 CI 门禁。
- [scripts/evidence_gate.py](scripts/evidence_gate.py) — 研究产物头门禁：校验 28 个必填字段、
  禁止用途清单、draft 状态与行级数据键；`--selfcheck` 可自证。

```bash
python3 scripts/phi_scan.py --help
python3 scripts/phi_scan.py --path . --strict --json
python3 scripts/evidence_gate.py --input assets/research-artifact-header.example.json --strict --json
python3 scripts/evidence_gate.py --selfcheck --json
```

## 模板资源

- [assets/audit-entry.example.json](assets/audit-entry.example.json) — 只增审计条目字段模板。
- [assets/research-artifact-header.example.json](assets/research-artifact-header.example.json) — 研究产物头模板。
- [assets/phi-field-taxonomy.md](assets/phi-field-taxonomy.md) — PHI/PII 字段分类速查。

## 核心原则（始终遵循）

1. **患者安全优先**：任何设计先问"会不会伤害患者"；红旗不可忽略，严重用药冲突必须阻断。
2. **边界先行**：研究草案与临床决策之间有硬边界；可能影响某个人的照护时立即停止并转有资质人员。
3. **数据最小化**：默认合成/聚合；行级 PHI 不进日志、URL、浏览器存储或分析链路。
4. **证据可追溯**：试验查询带日期与条件，研究产物带来源版本、禁止用途与人工审批状态。
5. **渐进式加载**：先读路由表与对应 `references/`，再动手；不凭记忆猜 API 字段与临床规则。
6. **明确边界**：脚本只做候选发现与字段校验，不给合规结论、不证明无 PHI、不替代专业判断。

## 与其他技能协作

- 通用安全审计、密钥与依赖 → `skills-repo/security-guardian`
- 通用 ML 与模型评测 → `skills-repo/machine-learning-engineer`
- 论文、文献与引文 → `skills-repo/academic-researcher`
- 数据库权限与 RLS 落地 → `skills-repo/database-engineer`
- API 与后端工程 → `skills-repo/ai-fullstack-engineer`
