#!/usr/bin/env python3
"""候选 PHI 字面量扫描器：对代码/配置/样例数据做本地正则初筛。

只报告候选，不作隐私合规判定，也不能证明文件中不存在 PHI。
支持 --help / --json / --strict / --selfcheck。
"""

import argparse
import json
import os
import re
import sys

# 每条规则只负责一个字段形态；大正则失配会静默，小正则便于定位。
RULES = [
    ("ssn_us", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("cn_mobile", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
    ("cn_id", re.compile(r"\b\d{17}[\dXx]\b")),
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    ("us_phone", re.compile(r"\b\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b")),
    ("mrn_label", re.compile(r"\b(?:mrn|medical record(?: no\.?)?|病案号)\s*[:=]?\s*[A-Z0-9-]{4,}\b", re.I)),
    ("dob_label", re.compile(r"\b(?:dob|date of birth|出生日期)\s*[:=]\s*\d{4}[-/]\d{1,2}[-/]\d{1,2}\b", re.I)),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".gz", ".woff", ".woff2", ".pyc", ".so", ".dylib"}
MAX_FILE_BYTES = 1_000_000
MAX_FILES = 500
MAX_FINDINGS = 200


def mask(text):
    """脱敏展示：保留前 2 后 2，中间以 * 替代。"""
    if len(text) <= 4:
        return "*" * len(text)
    return text[:2] + "*" * (len(text) - 4) + text[-2:]


def scan_text(name, text):
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for category, pattern in RULES:
            for m in pattern.finditer(line):
                out.append({
                    "file": name,
                    "line": lineno,
                    "category": category,
                    "match": mask(m.group(0)),
                })
    return out


def iter_files(path):
    if os.path.isfile(path):
        yield path
        return
    count = 0
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for f in sorted(files):
            if os.path.splitext(f)[1].lower() in SKIP_EXT:
                continue
            full = os.path.join(root, f)
            try:
                if os.path.getsize(full) > MAX_FILE_BYTES:
                    continue
            except OSError:
                continue
            count += 1
            if count > MAX_FILES:
                return
            yield full


def scan_path(path):
    findings = []
    scanned = 0
    for full in iter_files(path):
        try:
            with open(full, "r", encoding="utf-8") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError):
            continue
        scanned += 1
        findings.extend(scan_text(full, text))
    return scanned, findings


def selfcheck():
    # 分片拼接，避免脚本自身携带完整的疑似 PHI 字面量。
    bad = "\n".join([
        "ssn=" + "123" + "-45-6789",
        "mobile=" + "138" + "0013" + "8000",
        "id=" + "11010119900101123" + "X",
        "contact=" + "alice" + "@example.org",
        "tel=" + "(415) 555" + "-0123",
        "mrn: MRN" + "0042",
        "dob: 1990" + "-01-02",
    ])
    good = "\n".join([
        "patient_ref = 8f3c2e9a-0000-4000-8000-000000000000",
        "request_id = req_42",
        "status = draft",
        "no identifiers in this fixture",
    ])
    bad_categories = {f["category"] for f in scan_text("<bad>", bad)}
    good_findings = scan_text("<good>", good)
    expected = {"ssn_us", "cn_mobile", "cn_id", "email", "us_phone", "mrn_label", "dob_label"}
    missing = sorted(expected - bad_categories)
    ok = not missing and not good_findings
    return {
        "ok": ok,
        "expected_categories": sorted(expected),
        "detected_in_bad": sorted(bad_categories),
        "missing": missing,
        "good_findings": good_findings,
        "note": "bad 样本必须逐类命中；good 样本必须零误报。",
    }


def main():
    ap = argparse.ArgumentParser(description="本地候选 PHI 字面量扫描（初筛，非合规判定）")
    ap.add_argument("--path", default=".", help="要扫描的文件或目录（默认当前目录）")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出")
    ap.add_argument("--strict", action="store_true", help="发现任一候选时退出码 1（CI 门禁）")
    ap.add_argument("--selfcheck", action="store_true", help="运行内置好/坏样本自证门禁有效")
    args = ap.parse_args()

    if args.selfcheck:
        result = selfcheck()
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print("SELFCHECK PASS" if result["ok"] else "SELFCHECK FAIL")
            print("detected:", ", ".join(result["detected_in_bad"]))
            print("missing:", ", ".join(result["missing"]) or "none")
            print("good findings:", len(result["good_findings"]))
        return 0 if result["ok"] else 1

    if not os.path.exists(args.path):
        print(f"path not found: {args.path}", file=sys.stderr)
        return 2

    scanned, findings = scan_path(args.path)
    shown = findings[:MAX_FINDINGS]
    result = {
        "scanned_files": scanned,
        "total_findings": len(findings),
        "truncated": len(findings) > MAX_FINDINGS,
        "findings": shown,
        "caveat": "候选发现工具；需人工判读，不能证明无 PHI。",
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"scanned_files={scanned} findings={len(findings)}")
        for f in shown:
            print(f"{f['file']}:{f['line']} [{f['category']}] {f['match']}")
    return 1 if args.strict and findings else 0


if __name__ == "__main__":
    sys.exit(main())
