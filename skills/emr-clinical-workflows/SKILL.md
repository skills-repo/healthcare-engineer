---
name: emr-clinical-workflows
description: >-
  EMR/EHR 临床工作流能力：单页就诊流程、结构化病历模板、红旗症状不可忽略告警、
  检验结果参考区间标注、用药安全闭环与审计留痕。
  触发词："EMR"、"EHR"、"病历"、"就诊流程"、"处方"、"检验结果"、"临床模板"、"审计留痕"。
source:
  type: derived
  repo: affaan-m/ECC
  path: skills/healthcare-emr-patterns/SKILL.md
  version: 1.0.0
  updated: 2026-12-01
  upstream: https://github.com/affaan-m/ECC/blob/main/skills/healthcare-emr-patterns/SKILL.md
  derives_from: "改编自 affaan-m/ECC 的 healthcare-emr-patterns（skills.sh 11.6K installs，上游标注 Health1 Super Speciality Hospitals / Dr. Keyur Patel 贡献）：保留患者安全优先、单页就诊流、模板 redFlags 与用药安全闭环；本地化重写并补审计模板与脚本门禁交叉引用。"
metadata:
  author: skills-repo
  category: 数字医疗
  difficulty: 进阶
  version: 1.0.0
---

# EMR/EHR 临床工作流

> 好病历系统不是"字段齐全"，而是让风险在正确时刻以无法忽略的方式出现，并且每一次修改都可追溯。

## 何时使用

- 设计或改造门诊/住院就诊流程（主诉 → 病史 → 查体 → 体征 → 诊断 → 医嘱 → 计划）
- 实现结构化病历模板、快捷词 chips、必填字段与红旗触发规则
- 设计检验/影像结果展示（参考区间、危急值、趋势）
- 实现处方开立、药物相互作用检查与过敏史核对的交互闭环
- 为临床数据增加签名、锁定、打印与只读审计轨迹

## 患者安全四铁律

1. 任何设计决策先问："这会不会伤害患者？"
2. 药物相互作用必须告警，禁止静默通过；严重级别必须阻断。
3. 异常/危急检验值与体征必须显著标注并触发升级流程，不做可忽略的 toast。
4. 临床数据任何修改都要写审计记录；签名后数据锁定，更正走追加而非覆盖。

## 单页就诊流（改编自上游）

```
患者头栏（sticky，常驻）
├── 人口学信息、过敏史、当前用药
就诊流（纵向滚动，不切 Tab）
├── 1. 主诉（结构化模板 + 自由文本）
├── 2. 现病史
├── 3. 体格检查（按系统）
├── 4. 体征（自动触发临床评分）
├── 5. 诊断（ICD-10 / SNOMED 检索）
├── 6. 用药（药品库 + 相互作用检查）
├── 7. 检查（检验 / 影像申请）
├── 8. 计划与随访
└── 9. 签名 / 锁定 / 打印
```

## 模板字段与红旗

每个模板应显式声明：`id`、`name`、`chips`（可点症状）、`requiredFields`（必填数据点）、
`redFlags`（不可忽略告警）、`icdSuggestions`（预映射诊断码）。

- 红旗命中 → 全屏或内联持久告警，需临床人员书面确认原因后才可继续。
- 必填字段缺失 → 禁止签名；不要用默认值替代真实采集。
- 自由文本与结构化字段并存时，结构化字段是告警与统计的唯一可信来源。

## 用药安全闭环

```
选择药品
 → 查当前用药相互作用
 → 查本次就诊内医嘱相互作用
 → 查过敏史
 → 按体重/年龄/肾功能校验剂量
 → CRITICAL：阻断开立；填写 override 原因才能继续
 → MAJOR：显示警告并要求确认
 → 所有告警与 override 原因写入审计轨迹
```

相互作用知识库版本、来源与生效日期必须随告警展示；缺失版本时不得给出"无相互作用"的确定性结论。

## 检验结果呈现

- 同时显示数值、单位、参考区间与实验方法；跨实验室结果不可直接比较。
- 危急值走独立升级通道，并有"已通知/已接收"状态与时间戳。
- 趋势图只展示同一方法学下的数据序列，避免用不同参考区间拼曲线。

## 审计与交接

- 审计条目字段见 [assets/audit-entry.example.json](../../assets/audit-entry.example.json)；
  写入即不可更新/删除，详见 [references/phi-and-audit-playbook.md](../../references/phi-and-audit-playbook.md)。
- 交付检查清单：必填项校验、红旗告警、剂量校验、审计写入、签名锁定、无障碍输入（键盘可达/读屏可读）。

## 边界

只提供软件工作流与安全检查模式，不给出诊断、处方或剂量结论；实际临床规则须由机构 validated 系统与有资质人员确认。
本技能不替代隐私合规评审与法律顾问意见。
