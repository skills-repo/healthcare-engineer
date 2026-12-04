# 临床语音识别（ASR）边界与评估记录

> 增量参考：改编自 NVIDIA/skills 的 `digital-health-clinical-asr-*` 系列（skills.sh 1.9K installs，
> 上游 2026-12-04 活跃）。上游路径经 `git/trees/HEAD?recursive=1` 实测：
> `skills/digital-health-clinical-asr-eval/SKILL.md`。
> 本仓库不封装任何厂商 API 调用，只沉淀边界纪律与评估记录口径。

## 1. 第一原则：音频离开本地前必须披露

上游 eval 阶段会把 manifest 引用的音频与参考文本发送到外部 ASR 服务。
因此每次执行前必须显式告知用户：

| 发送内容 | 时机 | 约束 |
|----------|------|------|
| 音频片段（原始 PCM/WAV） | 每次 ASR 调用 | 只接受**合成音频**，禁止真实患者录音 |
| 参考转写文本与临床扩展元数据 | 同上 | 不得含 PHI |

"只是测一下效果"不构成使用真实患者录音的理由。

## 2. 飞轮阶段与出口条件

```
build（合成音频清单） → eval（打分与榜单） → finetune（有明确 KER 后再做）
        ↑                    │
        └────── 指标不达标时回到 build ──────┘
```

- 没有 manifest → 回到 build，不要凭空打分。
- 只想换模型/鉴权/部署 → 走厂商对应技能或文档，不在本链路内硬做。
- 已知关键错误率（KER）且要微调 → 进入 finetune；否则先加固 eval。

## 3. 评估记录最小字段

一次 ASR 评估记录至少包含：

- 模型名与版本、服务端点标识、评估日期；
- 数据来源声明（合成 / 非 PHI）与词表来源；
- WER / CER / KER / SER 四类指标与各自口径；
- 按 `ipa_source` 等诊断维度的分项结果；
- 失败样本的分类与处理决定（回 build / 微调 / 停止）。

指标名可以沿用厂商口径，但**不得**把榜单结果写成临床可用性结论。

## 4. 反模式

- 把真实问诊录音当作测试集上传到外部服务。
- 只报一个总 WER，不报诊断维度，导致临床术语错误被平均值掩盖。
- 未披露外部传输就调用 ASR。
- 把评估结果用于实时分诊或临床决策——超出研究边界。

## 5. 与其他层的关系

- 数据分类与 PHI 判定：[references/phi-and-audit-playbook.md](phi-and-audit-playbook.md)
- 研究产物硬边界：[references/clinical-evidence-workflows.md](clinical-evidence-workflows.md)
- 病历语音录入的交互安全：[references/patient-safety-and-emr.md](patient-safety-and-emr.md)
