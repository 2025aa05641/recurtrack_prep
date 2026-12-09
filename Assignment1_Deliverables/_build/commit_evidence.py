"""Generate the per-member commit-evidence tables (sections/commits_M1.md … M4.md).

The project folder is not yet a git repository, so commit hashes cannot be read. Each table
lists the files the member owns, grouped into the planned commits, with placeholders for the
hash and pull request, plus the git command that prints the real commits once the history
exists. Re-run after pushing to fill nothing by hand except the hashes.

Usage (repository root): python Assignment1_Deliverables/_build/commit_evidence.py
"""

import glob
import os
import subprocess

OUT = "Assignment1_Deliverables/_build/sections"
MEMBERS = {
    "M1": ("Bharath M", "feat/m1-bharath", ["src/recurtrack/nlu/*.py", "data/merchant_aliases.json",
            "data/nlu_train.jsonl", "data/nlu_eval.jsonl"],
           ["scripts/build_nlu_data.py", "scripts/evaluate_nlu.py", "scripts/evaluate_llm_nlu.py"],
           "tests/test_m1_nlu.py", "docs/members/M1_Bharath.md",
           "feat(nlu): hybrid intent classifier, entity rules, merchant normaliser"),
    "M2": ("Rakeshkumar Pudi", "feat/m2-rakeshkumar", ["src/recurtrack/detection/*.py", "src/recurtrack/schemas.py"],
           ["scripts/generate_statements.py", "scripts/evaluate_detection.py", "data/statements/*"],
           "tests/test_m2_detection.py", "docs/members/M2_Rakeshkumar.md",
           "feat(detection): ingestion, validation and recurring-charge detection"),
    "M3": ("Saravanan Nallamuthu", "feat/m3-saravanan", ["src/recurtrack/dialogue/*.py"], [],
           "tests/test_m3_dialogue.py", "docs/members/M3_Saravanan.md",
           "feat(dialogue): state machine, slot filling, references, corrections and undo"),
    "M4": ("Shweta Gaur", "feat/m4-shweta", ["src/recurtrack/llm/*.py", "src/recurtrack/ui/*.py",
            "src/recurtrack/config.py", "src/recurtrack/service.py", "src/recurtrack/api.py"],
           ["scripts/run_transcripts.py", "scripts/build_evidence.py", "scripts/check_secrets.py",
            "run_app.sh", "run_app.bat", "run_app_linux.sh"],
           "tests/test_m4_integration.py tests/test_use_cases.py tests/test_edge_cases.py",
           "docs/members/M4_Shweta.md",
           "feat(llm,ui): LLM client and providers, Streamlit UI, FastAPI, wiring"),
}


def expand(patterns):
    files = []
    for p in patterns:
        hits = sorted(glob.glob(p)) or [p]
        files += [h.replace("\\", "/") for h in hits if not h.endswith("__init__.py")]
    return files


def git_log(files):
    if not os.path.isdir(".git"):
        return None
    out = subprocess.run(["git", "log", "--format=%h|%ad|%s", "--date=short", "--", *files],
                         capture_output=True, text=True)
    return [line.split("|", 2) for line in out.stdout.splitlines() if line]


for m, (name, branch, code, scripts, tests, doc, msg) in MEMBERS.items():
    code_f, script_f, test_f = expand(code), expand(scripts), tests.split()
    lines = [f"#### Commit and pull-request evidence ({m}, {name})\n",
             f"Branch `{branch}` · Pull request: [TODO: PR link]\n"]
    log = git_log(code_f + script_f + test_f + [doc])
    if log:
        lines += ["| Commit | Date | Message |", "|---|---|---|"]
        lines += [f"| `{h}` | {d} | {s} |" for h, d, s in log]
    else:
        lines += ["| # | Planned commit message | Files | Commit hash |", "|---|---|---|---|",
                  f"| 1 | `{msg}` | " + ", ".join(f"`{f}`" for f in code_f) + " | [TODO] |"]
        if script_f:
            lines.append("| 2 | `feat(scripts): data, evaluation and tooling for " + m + "` | "
                         + ", ".join(f"`{f}`" for f in script_f) + " | [TODO] |")
        lines += [f"| {3 if script_f else 2} | `test({m.lower()}): unit tests` | "
                  + ", ".join(f"`{f}`" for f in test_f) + " | [TODO] |",
                  f"| {4 if script_f else 3} | `docs({m.lower()}): member document` | `{doc}` | [TODO] |",
                  f"| {5 if script_f else 4} | Own improvement (member's choice) | [TODO] | [TODO] |\n"]
    all_files = " ".join(code_f + script_f + test_f + [doc])
    lines += ["To list the real commits once pushed:\n", "```",
              f"git log --format=\"%h %ad %s\" --date=short -- {all_files}", "```\n"]
    with open(f"{OUT}/commits_{m}.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(m, len(code_f + script_f), "files")
