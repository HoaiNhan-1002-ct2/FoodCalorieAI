from pathlib import Path
from collections import Counter
import csv
import json
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

print("=== STEP 136.7.1 ===")

SOURCE = Path("evaluation/system_testing")
OUTPUT = Path("reports/system_testing")

OUTPUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "figure.dpi": 150,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

# ==========================================
# 1. Read actual test results
# ==========================================

api_path = SOURCE / "api_results.xml"
ai_path = SOURCE / "ai_pipeline_results.json"

for path in (api_path, ai_path):
    if not path.is_file():
        raise FileNotFoundError(path)

xml_root = ET.parse(api_path).getroot()

api_cases = xml_root.findall(".//testcase")

api_counts = Counter()

for case in api_cases:
    if case.find("failure") is not None:
        api_counts["failed"] += 1
    elif case.find("error") is not None:
        api_counts["errors"] += 1
    elif case.find("skipped") is not None:
        api_counts["skipped"] += 1
    else:
        api_counts["passed"] += 1

api_total = len(api_cases)
api_passed = api_counts["passed"]

ai_report = json.loads(
    ai_path.read_text(encoding="utf-8-sig")
)

ai = ai_report["summary"]

assert api_total == 81
assert api_passed == 81

assert ai["total_tests"] == 40
assert ai["passed"] == 40
assert ai["failed"] == 0
assert ai["image_passed"] == 30

total_tests = api_total + ai["total_tests"]
total_passed = api_passed + ai["passed"]

print("API tests:", api_passed, "/", api_total)
print("AI tests:", ai["passed"], "/", ai["total_tests"])
print("Total:", total_passed, "/", total_tests)

# ==========================================
# 2. Confirmed historical results
# ==========================================

# Group counts from the completed API test run.
# Manual regression result confirmed by user.
# Frontend values from Vite and Oxlint logs.

groups = [
    ("Authentication", 10, 10),
    ("Security and authorization", 22, 22),
    ("User profile", 8, 8),
    ("Nutrition diary", 10, 10),
    ("Nutrition goals", 7, 7),
    ("Analysis history", 5, 5),
    ("Administration", 8, 8),
    ("Nutrition and system", 7, 7),
    ("Schema validation", 4, 4),
    ("AI pipeline", 40, 40),
]

assert sum(row[1] for row in groups) == total_tests
assert sum(row[2] for row in groups) == total_passed

frontend = [
    ("Main JavaScript", 955.16, 270.13, "kB"),
    ("Main JavaScript gzip", 282.45, 84.84, "kB"),
    ("Main CSS", 121.03, 68.06, "kB"),
    ("Main CSS gzip", 20.89, 12.67, "kB"),
    ("Lint warnings", 14, 6, "warnings"),
    ("Lint errors", 0, 0, "errors"),
    ("JavaScript chunks", 1, 12, "chunks"),
    ("Build time", 1.44, 1.22, "seconds"),
]

manual = {
    "total": 12,
    "passed": 12,
    "failed": 0,
    "environment": "Production preview",
    "source": "User-confirmed manual regression",
}

# ==========================================
# 3. Export CSV
# ==========================================

with (OUTPUT / "test_cases_summary.csv").open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.writer(f)

    writer.writerow([
        "group", "total", "passed",
        "failed", "pass_rate_percent"
    ])

    for name, total, passed in groups:
        writer.writerow([
            name, total, passed,
            total - passed,
            round(passed / total * 100, 2)
        ])

    writer.writerow([
        "TOTAL", total_tests, total_passed,
        total_tests - total_passed,
        round(total_passed / total_tests * 100, 2)
    ])

with (OUTPUT / "frontend_optimization.csv").open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.writer(f)

    writer.writerow([
        "metric", "before", "after",
        "unit", "reduction_percent"
    ])

    for name, before, after, unit in frontend:
        reduction = (
            round((before - after) / before * 100, 2)
            if before else None
        )

        writer.writerow([
            name, before, after, unit, reduction
        ])

# ==========================================
# 4. Export JSON summary
# ==========================================

summary = {
    "project": "FoodCalorieAI",
    "automated_tests": {
        "total": total_tests,
        "passed": total_passed,
        "failed": total_tests - total_passed,
        "pass_rate_percent": round(
            total_passed / total_tests * 100, 2
        ),
        "api_and_schema": {
            "total": api_total,
            **dict(api_counts)
        },
        "ai_pipeline": ai
    },
    "manual_regression": manual,
    "test_groups": [
        {
            "name": name,
            "total": total,
            "passed": passed,
            "failed": total - passed
        }
        for name, total, passed in groups
    ],
    "frontend": [
        {
            "metric": name,
            "before": before,
            "after": after,
            "unit": unit
        }
        for name, before, after, unit in frontend
    ],
    "limitations": [
        "Test pass rate is not AI accuracy.",
        "Four food images had no detections.",
        "Per-food mass allocation lacks measured ground truth.",
        "API timing excludes network and browser rendering.",
        "Six lint warnings remain.",
        "Admin chunk remains above 500 kB.",
        "Frontend reduction refers to entry bundles.",
        "Manual regression is user-confirmed, not automated."
    ]
}

(OUTPUT / "system_test_summary.json").write_text(
    json.dumps(summary, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

# ==========================================
# 5. Test results chart
# ==========================================

ordered = sorted(groups, key=lambda row: row[1])

fig, ax = plt.subplots(figsize=(10, 6))

names = [row[0] for row in ordered]
values = [row[2] for row in ordered]

bars = ax.barh(
    names, values,
    color="#16a34a"
)

for bar, value in zip(bars, values):
    ax.text(
        value + 0.5,
        bar.get_y() + bar.get_height() / 2,
        f"{value}/{value}",
        va="center"
    )

ax.set_xlim(0, max(values) + 7)
ax.set_xlabel("Number of passed tests")
ax.set_title("FoodCalorieAI - Automated Test Results")
ax.grid(axis="x", alpha=0.2)

fig.tight_layout()
fig.savefig(
    OUTPUT / "test_results.png",
    bbox_inches="tight"
)
plt.close(fig)

# ==========================================
# 6. AI detection distribution
# ==========================================

labels = [
    "No detection",
    "Single food",
    "Multiple foods"
]

values = [
    ai["no_food_images"],
    ai["single_food_images"],
    ai["multiple_food_images"]
]

fig, ax = plt.subplots(figsize=(8, 6))

ax.pie(
    values,
    labels=labels,
    autopct="%1.1f%%",
    startangle=90,
    colors=["#94a3b8", "#3b82f6", "#16a34a"],
    wedgeprops={"width": 0.38, "edgecolor": "white"}
)

ax.text(
    0, 0.05,
    str(ai["image_count"]),
    ha="center",
    va="center",
    fontsize=30,
    fontweight="bold"
)

ax.text(
    0, -0.15, "Test images",
    ha="center", va="center"
)

ax.set_title("AI Detection Distribution")

fig.tight_layout()
fig.savefig(
    OUTPUT / "ai_detection_distribution.png",
    bbox_inches="tight"
)
plt.close(fig)

# ==========================================
# 7. AI response time
# ==========================================

labels = [
    "Minimum", "Median", "Mean", "P95", "Maximum"
]

values = [
    ai["min_response_ms"],
    ai["median_response_ms"],
    ai["mean_response_ms"],
    ai["p95_response_ms"],
    ai["max_response_ms"]
]

fig, ax = plt.subplots(figsize=(9, 5))

bars = ax.bar(
    labels, values,
    color="#3b82f6",
    width=0.6
)

for bar, value in zip(bars, values):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        value + max(values) * 0.025,
        f"{value:.2f}",
        ha="center"
    )

ax.set_ylim(0, max(values) * 1.16)
ax.set_ylabel("Response time (ms)")
ax.set_title("AI Pipeline Response Time - CPU")
ax.grid(axis="y", alpha=0.2)

fig.tight_layout()
fig.savefig(
    OUTPUT / "ai_response_time.png",
    bbox_inches="tight"
)
plt.close(fig)

# ==========================================
# 8. Frontend optimization chart
# ==========================================

metrics = frontend[:3]

fig, ax = plt.subplots(figsize=(10, 5.5))

positions = list(range(len(metrics)))

before = [row[1] for row in metrics]
after = [row[2] for row in metrics]

bars_before = ax.bar(
    [x - 0.18 for x in positions],
    before,
    width=0.36,
    label="Before",
    color="#94a3b8"
)

bars_after = ax.bar(
    [x + 0.18 for x in positions],
    after,
    width=0.36,
    label="After",
    color="#16a34a"
)

for bars in (bars_before, bars_after):
    for bar in bars:
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 15,
            f"{bar.get_height():.2f}",
            ha="center",
            fontsize=10
        )

ax.set_xticks(
    positions,
    ["Main JS", "Main JS gzip", "Main CSS"]
)

ax.set_ylim(0, max(before) * 1.15)
ax.set_ylabel("Size (kB)")
ax.set_title("Frontend Entry Bundle Optimization")
ax.legend()
ax.grid(axis="y", alpha=0.2)

fig.tight_layout()
fig.savefig(
    OUTPUT / "frontend_optimization.png",
    bbox_inches="tight"
)
plt.close(fig)

# ==========================================
# 9. Generate Markdown report
# ==========================================

lines = [
    "# FoodCalorieAI - System Test Report",
    "",
    "## Automated tests",
    "",
    "| Group | Total | Passed | Failed |",
    "|---|---:|---:|---:|"
]

for name, total, passed in groups:
    lines.append(
        f"| {name} | {total} | {passed} | "
        f"{total - passed} |"
    )

lines.extend([
    f"| **TOTAL** | **{total_tests}** | "
    f"**{total_passed}** | **0** |",
    "",
    "![Test results](test_results.png)",
    "",
    "## Manual production regression",
    "",
    "- Total: 12",
    "- Passed: 12",
    "- Failed: 0",
    "- Source: User-confirmed manual testing.",
    "",
    "## AI pipeline",
    "",
    "| Metric | Value |",
    "|---|---:|"
])

for key, value in ai.items():
    lines.append(f"| {key} | {value} |")

lines.extend([
    "",
    "![Detection distribution](ai_detection_distribution.png)",
    "",
    "![Response time](ai_response_time.png)",
    "",
    "## Frontend optimization",
    "",
    "| Metric | Before | After | Unit |",
    "|---|---:|---:|---|"
])

for name, before, after, unit in frontend:
    lines.append(
        f"| {name} | {before} | {after} | {unit} |"
    )

lines.extend([
    "",
    "![Frontend optimization](frontend_optimization.png)",
    "",
    "## Limitations",
    ""
])

for item in summary["limitations"]:
    lines.append("- " + item)

lines.extend([
    "",
    "## Conclusion",
    "",
    "All 121 automated tests passed within the tested scope.",
    "All 12 manual production regression checks were confirmed.",
    "The production build completed successfully.",
    "These results do not establish perfect AI accuracy or security.",
    ""
])

(OUTPUT / "SYSTEM_TEST_REPORT.md").write_text(
    "\n".join(lines),
    encoding="utf-8"
)

# ==========================================
# 10. Verify generated files
# ==========================================

expected = [
    "SYSTEM_TEST_REPORT.md",
    "system_test_summary.json",
    "test_cases_summary.csv",
    "frontend_optimization.csv",
    "test_results.png",
    "ai_detection_distribution.png",
    "ai_response_time.png",
    "frontend_optimization.png"
]

print("\n=== GENERATED REPORT FILES ===")

for name in expected:
    path = OUTPUT / name

    assert path.is_file()
    assert path.stat().st_size > 0

    print(
        "[PASS]", name,
        "|", round(path.stat().st_size / 1024, 2),
        "KiB"
    )

print("\n=== FINAL SUMMARY ===")
print("Automated tests: 121/121")
print("Manual regression: 12/12")
print("Automated pass rate: 100%")
print("Report files:", len(expected))
print("Output:", OUTPUT.resolve())
print("=== END STEP 136.7.1 ===")
