#!/usr/bin/env python3
"""LAB-ONLY: nist-csf-mapping-playbook POC.

The mapping ledger as a falsifiable object: each CSF subcategory cell
carries its evidence artifact, validation state, last-validated date, and
-- for detection cells -- the ATT&CK technique it is supposed to catch.
The POC computes the rot report: stale fast-rotting cells, the
tested-and-missed backlog, and vendor-imported colors that never earned
a test. Run against YOUR lab ledger only.

Live mode:  ./nist-csf-mapping-playbook-poc.py ledger.json
Selftest:   ./nist-csf-mapping-playbook-poc.py --selftest

Expected selftest output:
    == mapping ledger rot report ==
    [STALE] DE.CM-01 (detection): last validated 2025-03-01 -- rules rot in months
    [MISS]  PR.AA-05 / T1558.003: tested-and-missed -- backlog item with technique ID
    [VENDOR] DE.AE-02: colored from vendor matrix, no validation record
    [OK]    GV.PO-01 (policy): slow-rot, evidence current
    coverage: 4 cells, 1 stale, 1 missed, 1 vendor-imported -- 1 honest
    verdict: friction belongs on the direction of green
"""
import datetime, json, sys

TODAY = datetime.date(2026, 12, 10)
LEDGER = [
    {"csf": "DE.CM-01", "kind": "detection", "evidence": "siem-rules-export.json",
     "state": "tested-and-detected", "technique": "T1046", "validated": "2025-03-01"},
    {"csf": "PR.AA-05", "kind": "process", "evidence": "access-review-minutes.pdf",
     "state": "tested-and-missed", "technique": "T1558.003", "validated": "2026-11-01"},
    {"csf": "DE.AE-02", "kind": "detection", "evidence": "vendor-matrix.pdf",
     "state": "covered", "technique": "T1059.001", "validated": None},
    {"csf": "GV.PO-01", "kind": "policy", "evidence": "policy-v7.pdf",
     "state": "covered", "technique": None, "validated": "2026-10-15"},
]


def report(cells, out):
    out.append("== mapping ledger rot report ==")
    counts = {"stale": 0, "missed": 0, "vendor": 0, "ok": 0}
    for c in cells:
        age = (TODAY - datetime.date.fromisoformat(c["validated"])).days \
            if c["validated"] else None
        if c["evidence"].startswith("vendor"):
            out.append("[VENDOR] %s: colored from vendor matrix, no validation record" % c["csf"])
            counts["vendor"] += 1
        elif c["state"] == "tested-and-missed":
            out.append("[MISS]  %s / %s: tested-and-missed -- backlog item with technique ID"
                       % (c["csf"], c["technique"]))
            counts["missed"] += 1
        elif c["kind"] == "detection" and (age is None or age > 180):
            out.append("[STALE] %s (detection): last validated %s -- rules rot in months"
                       % (c["csf"], c["validated"]))
            counts["stale"] += 1
        else:
            out.append("[OK]    %s (%s): slow-rot, evidence current" % (c["csf"], c["kind"]))
            counts["ok"] += 1
    out.append("coverage: %d cells, %d stale, %d missed, %d vendor-imported -- %d honest"
               % (len(cells), counts["stale"], counts["missed"],
                  counts["vendor"], counts["ok"]))
    out.append("verdict: friction belongs on the direction of green")
    return counts


def main():
    out = []
    if "--selftest" in sys.argv:
        c = report(LEDGER, out)
        assert c == {"stale": 1, "missed": 1, "vendor": 1, "ok": 1}, c
        print("\n".join(out))
        print("selftest: PASS")
        return 0
    if len(sys.argv) < 2:
        print("usage: %s <ledger.json> | --selftest" % sys.argv[0])
        return 2
    report(json.load(open(sys.argv[1])), out)
    print("\n".join(out))
    return 1


if __name__ == "__main__":
    sys.exit(main())
