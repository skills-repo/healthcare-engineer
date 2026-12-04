---
name: phi-privacy-guardrails
description: >-
  医疗数据 PHI/PII 防护能力：数据分类分级、行级访问控制、只增不改审计轨迹、
  日志/URL/浏览器存储泄漏面排查、去标识化流程与候选 PHI 扫描门禁。
  触发词："PHI"、"PII"、"HIPAA"、"GDPR"、"去标识化"、"行级安全"、"审计日志"、"患者隐私"。
source:
  type: derived
  repo: affaan-m/ECC
  path: skills/healthcare-phi-compliance/SKILL.md
  version: 1.0.0
  updated: 2026-12-01
  upstream: https://github.com/affaan-m/ECC/blob/main/skills/healthcare-phi-compliance/SKILL.md
  derives_from: "改编自 affaan-m/ECC 的 healthcare-phi-compliance（skills.sh 11.7K installs，上游标注 Health1 Super Speciality Hospitals / Dr. Keyur Patel 贡献）：保留三层模型（分类/访问控制/审计）、RLS 与审计只增策略、常见泄漏面清单；本地化重写并补确定性扫描脚本与去标识化边界。"
metadata:
  author: skills-repo
  category: 数字医疗
  difficulty: 进阶
  version: 1.0.0
---

# 医疗数据 PHI/PII 防护

> 保护患者数据不是"加个鉴权"，而是分层回答三个问题：什么算敏感、谁能看见、谁曾经看过。

## 何时使用

- 任何功能要读写患者、医护或保险/理赔数据
- 设计多租户临床库的权限模型与数据库行级安全（RLS）
- 排查日志、错误信息、URL、浏览器存储中的 PHI 泄漏
- 构建或评审访问审计轨迹（谁、何时、对哪条记录、做了什么）
- 为测试/分析数据做去标识化与披露控制

## 三层模型

1. **分类（classification）**：先标出 PHI 与 PII 字段，再谈技术控制。
2. **访问控制（access control）**：默认最小授权，按机构/科室/岗位scope，绝不按"登录即可见"。
3. **审计（audit）**：每次访问与修改都落不可篡改记录；审计表只允许 INSERT。

### 分类速查

- **PHI**：可识别患者且与健康相关的数据——姓名、生日、地址、电话、邮箱、国民 ID、病案号、
  诊断、用药、检验、影像、保险与理赔、就诊/住院记录，或这些字段的组合。
- **医疗场景 PII**：医护个人信息、薪酬与银行信息、供应商付款信息。
- 单个字段看似无害时，仍要按**组合可识别性**判定；日期 + 邮编 + 性别可能构成重识别风险。

完整字段 taxonomy 见 [assets/phi-field-taxonomy.md](../../assets/phi-field-taxonomy.md)。

## 行级安全与只增审计（模式）

```sql
ALTER TABLE patients ENABLE ROW LEVEL SECURITY;

CREATE POLICY staff_read_own_facility ON patients FOR SELECT TO authenticated
  USING (facility_id IN (
    SELECT facility_id FROM staff_assignments
    WHERE user_id = auth.uid() AND role IN ('doctor','nurse','lab_tech','admin')
  ));

CREATE POLICY audit_insert_only ON audit_log FOR INSERT TO authenticated
  WITH CHECK (user_id = auth.uid());
CREATE POLICY audit_no_update ON audit_log FOR UPDATE USING (false);
CREATE POLICY audit_no_delete ON audit_log FOR DELETE USING (false);
```

策略是模式示例，落地前必须按本机数据库与机构授权矩阵复核，不要直接照抄上线。

## 常见泄漏面（逐项排查）

| 泄漏面 | 禁止做法 | 替代做法 |
|--------|----------|----------|
| 错误信息 | 把患者对象或病案号回传客户端 | 客户端只收到不透明错误码；细节留服务端 |
| 控制台/日志 | 打印完整患者对象 | 只打印不透明 UUID 与事件类型 |
| URL 参数 | 路径/查询串放姓名、病案号、身份证 | 仅使用不透明 UUID |
| 浏览器存储 | PHI 写入 localStorage/sessionStorage | 仅内存驻留、按需获取、页面退出即清 |
| 备份与导出 | 全量导出无脱敏、无审批 | 去标识化 + 审批 + 导出审计 |

## 候选 PHI 扫描（确定性门禁）

对代码、配置、样例数据跑本地正则扫描，定位疑似身份证号/电话/邮箱/病案号等字面量；
脚本只给候选，不作隐私合规判定，也不能证明"没有 PHI"。

```bash
python3 scripts/phi_scan.py --help
python3 scripts/phi_scan.py --path . --strict --json
python3 scripts/phi_scan.py --selfcheck --json
```

## 去标识化与研究数据

- 研究/分析产出只允许合成或聚合数据；行级患者数据不得进入分析产物。
- 去标识化前先定披露阈值、数据截止日、人群与排除项，并记录转换过程。
- 研究产物的 artifact header 与硬边界见
  [skills/research-cds-evaluation/SKILL.md](../research-cds-evaluation/SKILL.md) 与
  [references/clinical-evidence-workflows.md](../../references/clinical-evidence-workflows.md)。

## 边界

本技能提供工程防护模式与自检，不给出 HIPAA/GDPR/DISHA 等法律合规结论；
合规声明必须由机构法务/合规负责人出具。详见
[references/phi-and-audit-playbook.md](../../references/phi-and-audit-playbook.md)。
