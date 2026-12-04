#!/usr/bin/env python3
"""研究产物头门禁：校验研究型 CDS 草案的必填字段、禁止用途与数据级别。

只查字段与状态，不证明研究质量、临床效用或合规性。
支持 --help / --json / --strict / --selfcheck。
"""

import argparse
import json
import sys

REQUIRED = [
    "artifact_type", "title", "version", "status", "owner", "date", "change_summary",
    "intended_purpose", "intended_users", "population_scope", "decision_role",
    "prohibited_uses", "data_level", "phi_confirmation", "limitations", "uncertainty",
    "foreseeable_failure_modes", "external_validation_status", "subgroup_applicability",
    "human_review_roles", "approval_status", "source_citations", "monitoring",
    "change_control", "retirement", "audit_expectations", "safety_statement",
]

SAFETY_STATEMENT = "Not for patient care or live clinical use."

# 行级患者数据键；出现即拒绝（脚本无法自行确认数据已合成）。
ROW_LEVEL_KEYS = {
    "patient_id", "patient_name", "name", "dob", "date_of_birth", "ssn",
    "medical_record_number", "mrn", "phone", "email", "address",
    "free_text", "narrative", "image", "waveform", "genomic_sequence", "raw_rows",
}

PROHIBITED_KEYWORDS = [
    "diagnos", "treatment", "dose", "triage", "patient-specific", "bedside",
    "clinical decision", "professional judgment", "regulatory", "compliance",
]


def find_row_keys(obj, path="$"):
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if str(k).lower() in ROW_LEVEL_KEYS:
                hits.append(f"{path}.{k}")
            hits.extend(find_row_keys(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits.extend(find_row_keys(v, f"{path}[{i}]"))
    return hits


def validate(artifact):
    errors = []
    warnings = []

    if not isinstance(artifact, dict):
        return {"ok": False, "errors": ["E_ROOT: artifact must be a JSON object"], "warnings": []}

    for key in REQUIRED:
        value = artifact.get(key)
        if value is None or value == "" or value == [] or value == {}:
            errors.append(f"E_MISSING: {key}")

    if artifact.get("safety_statement") != SAFETY_STATEMENT:
        errors.append("E_SAFETY: safety_statement mismatch")

    status = str(artifact.get("status", "")).lower()
    approval = str(artifact.get("approval_status", "")).lower()
    if status in ("approved", "final"):
        errors.append("E_STATUS: Agent 不得把产物标为 approved/final；须由有资质人员审批")
    if approval.startswith("approved"):
        errors.append("E_APPROVAL: Agent 不得自行标记 approved")

    uses = artifact.get("prohibited_uses")
    if isinstance(uses, list):
        if len(uses) < 6:
            errors.append("E_PROHIBITED_USES: 禁止用途清单少于 6 条")
        text = " ".join(str(u) for u in uses).lower()
        missing = [k for k in PROHIBITED_KEYWORDS if k not in text]
        if missing:
            errors.append("E_PROHIBITED_USES: 缺少关键词 " + ", ".join(missing))
    elif "E_MISSING: prohibited_uses" not in errors:
        errors.append("E_PROHIBITED_USES: 必须是字符串列表")

    cites = artifact.get("source_citations")
    if isinstance(cites, list):
        if not cites:
            errors.append("E_CITATIONS: 来源引用为空")
        else:
            for i, c in enumerate(cites):
                if not isinstance(c, dict) or not (c.get("version") or c.get("date")):
                    errors.append(f"E_CITATIONS: [{i}] 缺少 version 或 date")
    elif "E_MISSING: source_citations" not in errors:
        errors.append("E_CITATIONS: 必须是对象列表")

    data_level = str(artifact.get("data_level", "")).lower()
    if data_level and not any(k in data_level for k in ("synthetic", "aggregate", "合成", "聚合")):
        errors.append("E_DATA_LEVEL: 只允许 synthetic 或 aggregate")
    confirmation = str(artifact.get("phi_confirmation", "")).lower()
    if confirmation and not any(k in confirmation for k in ("no phi", "无 phi", "无phi", "no raw")):
        errors.append("E_PHI_CONFIRMATION: 未确认无 PHI/原始行")

    hits = find_row_keys(artifact)
    if hits:
        errors.append("E_ROW_LEVEL: 疑似行级数据键 " + ", ".join(sorted(set(hits))[:10]))

    if artifact.get("date") and artifact.get("status") != "draft":
        warnings.append("W_STATUS: 建议保持 draft 直到人工审批")

    return {"ok": not errors, "errors": errors, "warnings": warnings}


def good_sample():
    return {
        "artifact_type": "intended_use", "title": "示例研究产物", "version": "0.1.0",
        "status": "draft", "owner": "research-team", "date": "2026-12-05",
        "change_summary": "initial draft", "intended_purpose": "method transparency",
        "intended_users": "researchers", "population_scope": "aggregate",
        "decision_role": "none", "prohibited_uses": [
            "no diagnosis", "no treatment recommendation", "no dose calculation",
            "no triage", "no patient-specific decision", "no automated clinical decision",
            "not for bedside use", "does not replace professional judgment",
            "no regulatory or compliance claim",
        ],
        "data_level": "synthetic", "phi_confirmation": "no PHI or raw rows supplied",
        "limitations": "draft only", "uncertainty": "unknown", "foreseeable_failure_modes": "bias",
        "external_validation_status": "not performed", "subgroup_applicability": "not assessed",
        "human_review_roles": "qualified clinician", "approval_status": "pending",
        "source_citations": [{"title": "example", "version": "1"}],
        "monitoring": "planned", "change_control": "versioned", "retirement": "on request",
        "audit_expectations": "changes logged", "safety_statement": SAFETY_STATEMENT,
    }


def selfcheck():
    good = good_sample()
    bad = json.loads(json.dumps(good))
    bad["status"] = "approved"
    bad["approval_status"] = "approved_by_agent"
    bad["safety_statement"] = "for clinical use"
    bad["prohibited_uses"] = ["no diagnosis"]
    bad.pop("owner")
    bad["source_citations"] = [{"title": "missing version"}]
    bad["raw_rows"] = [{"patient_id": "x"}]

    g = validate(good)
    b = validate(bad)
    needed = {"E_MISSING", "E_SAFETY", "E_STATUS", "E_APPROVAL", "E_PROHIBITED_USES", "E_CITATIONS", "E_ROW_LEVEL"}
    seen = {e.split(":", 1)[0] for e in b["errors"]}
    ok = g["ok"] and needed.issubset(seen)
    return {
        "ok": ok, "good_errors": g["errors"], "bad_error_codes": sorted(seen),
        "missing_codes": sorted(needed - seen),
        "note": "好样本必须零 error；坏样本必须逐类命中。",
    }


def main():
    ap = argparse.ArgumentParser(description="研究型 CDS 产物头门禁（非合规判定）")
    ap.add_argument("--input", help="待校验的 JSON 文件")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出")
    ap.add_argument("--strict", action="store_true", help="有 error 时退出码 1")
    ap.add_argument("--selfcheck", action="store_true", help="运行内置好/坏样本自证门禁有效")
    args = ap.parse_args()

    if args.selfcheck:
        result = selfcheck()
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else
              ("SELFCHECK PASS" if result["ok"] else "SELFCHECK FAIL") +
              ("\nmissing: " + ", ".join(result["missing_codes"]) if not result["ok"] else ""))
        return 0 if result["ok"] else 1

    if not args.input:
        ap.error("--input is required unless --selfcheck is used")
    try:
        with open(args.input, "r", encoding="utf-8") as fh:
            artifact = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot read {args.input}: {exc}", file=sys.stderr)
        return 2

    result = validate(artifact)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("PASS" if result["ok"] else "FAIL")
        for e in result["errors"]:
            print("  " + e)
        for w in result["warnings"]:
            print("  " + w)
    return 1 if args.strict and not result["ok"] else 0


if __name__ == "__main__":
    sys.exit(main())
