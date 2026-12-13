"""Check Duvet traceability independently of runtime test execution."""
from scripts.catalog import ROOT, read


def check(statuses, expected):
    if not expected or len(statuses) != expected:
        raise ValueError(f"Expected {expected} requirements, got {len(statuses)}")
    for key, row in statuses.items():
        if row.get("incomplete") or not row.get("citation") or not row.get("test"):
            raise ValueError(f"Requirement {key} needs implementation and test coverage: {row}")
    print(f"All {expected} weekly requirements have implementation and test references")


if __name__ == "__main__":
    spec = (ROOT / "openspec/specs/weekly-pipeline/spec.md").read_text()
    report = read(ROOT / ".duvet/reports/report.json")
    check(report["statuses"], spec.count("### Requirement: "))
