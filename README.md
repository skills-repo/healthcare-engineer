# healthcare-engineer · 数字医疗工程技能库

面向医疗软件与研究文档的 superpower 技能库（L1 路由 + L2 playbook + L3 子技能 + L4 脚本 + L5 模板）。
覆盖 EMR/EHR 就诊工作流、PHI/PII 防护与审计、ClinicalTrials.gov 试验检索、研究型 CDS 评估产物，
用确定性门禁把"能生成文本"升级为"边界清楚、证据可追溯、人工审批闭环"。

聚焦**医疗软件与研究文档工程**，不替代临床判断、机构 validated 系统或法务合规结论。
与 `skills-repo/security-guardian`（通用安全）、`skills-repo/machine-learning-engineer`（通用 ML）、
`skills-repo/academic-researcher`（论文文献）协作而非重叠。

## 安装

```bash
# 整库安装（推荐）—— 路由层 + 全部 references/scripts/assets + 子技能
npx skills add skills-repo/healthcare-engineer

# 单技能安装 —— 只要某一个细粒度能力
npx skills add skills-repo/healthcare-engineer@emr-clinical-workflows
npx skills add skills-repo/healthcare-engineer@phi-privacy-guardrails
npx skills add skills-repo/healthcare-engineer@clinical-trials-query
npx skills add skills-repo/healthcare-engineer@research-cds-evaluation
```

> 若 `@` 语法在个别环境失效（根技能遮蔽），可用子路径 URL，例如：
> `npx skills add https://github.com/skills-repo/healthcare-engineer/tree/main/skills/emr-clinical-workflows`

## 技能清单

| 子技能 | 说明 | 来源 |
|--------|------|------|
| `emr-clinical-workflows` | 单页就诊流、结构化模板、红旗告警、用药安全闭环、审计签名 | derived ← affaan-m/ECC（11.6K installs） |
| `phi-privacy-guardrails` | PHI/PII 分类、RLS、只增审计、泄漏面排查、去标识化 | derived ← affaan-m/ECC（11.7K installs） |
| `clinical-trials-query` | ClinicalTrials.gov API v2 检索、字段限定、分页与入排标准 | derived ← google-deepmind/science-skills（2.8K installs） |
| `research-cds-evaluation` | 研究型 CDS 产物头、证据档、数据闸门与人工审批 | derived ← K-Dense-AI/scientific-agent-skills（2.3K installs） |

4 个子技能全部为 `derived`（100% ≥ 75%）。上游仓库均经 `gh api` 核实 90 天内活跃，
技能路径经 `git/trees/HEAD?recursive=1` 实测；详见决策记录。

## 目录结构

```
healthcare-engineer/
├── SKILL.md                              # L1 路由层
├── references/                           # L2 深层 playbook
│   ├── patient-safety-and-emr.md         # 患者安全、就诊流、用药与检验
│   ├── phi-and-audit-playbook.md         # 分类、权限、审计、泄漏面、响应
│   ├── clinical-evidence-workflows.md    # 试验检索 → CDS 评估链路
│   └── clinical-asr-boundaries.md        # 临床语音传输披露与评估边界
├── skills/                               # L3 细粒度子技能（4 个）
├── scripts/                              # L4 确定性门禁
│   ├── phi_scan.py                       # 候选 PHI 字面量扫描
│   └── evidence_gate.py                  # 研究产物头校验
├── assets/                               # L5 模板
│   ├── audit-entry.example.json
│   ├── research-artifact-header.example.json
│   └── phi-field-taxonomy.md
├── AGENTS.md
├── LICENSE
└── .gitignore
```

## 确定性门禁

```bash
python3 scripts/phi_scan.py --selfcheck --json
python3 scripts/phi_scan.py --path . --strict --json
python3 scripts/evidence_gate.py --selfcheck --json
python3 scripts/evidence_gate.py --input assets/research-artifact-header.example.json --strict --json
```

两个脚本均支持 `--help` / `--json` / `--strict` / `--selfcheck`；`--selfcheck` 用内置好/坏样本自证门禁有效。
脚本只做候选发现与字段校验，不证明无 PHI，也不构成合规结论。

## 边界与安全

- 可能影响某个人的照护时（诊断、治疗、剂量、分诊），立即停止并转有资质医疗人员。
- 研究产物只允许合成或聚合数据；产物在人工签字前保持 `draft`。
- 真实患者音频不得进入任何外部 ASR 服务；合成音频的传输也须事先披露。
- 不声称 FDA 授权、监管符合或 HIPAA/GDPR 合规；这类声明由机构法务/合规负责人出具。

## License

MIT
