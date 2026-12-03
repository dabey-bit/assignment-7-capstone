"""Rebuild the Assignment 7 report and matrix from the saved DEMO exports."""

from collections import Counter
from html import escape
import json
from pathlib import Path
from statistics import median, quantiles

import check_a7 as a7


ROOT = Path(__file__).resolve().parent
RUNS = (
    ("Baseline", "data/superseded/demo_baseline_02.csv", None),
    ("Timing smoke", "data/demo_instrumented_03.csv", "a7-timing-smoke"),
    ("Quiet", "data/quiet_01_quiet.csv", "quiet_01"),
    ("Muted video", "data/video_02_muted.csv", "video_02"),
    ("Human quiet repeat", "data/quiet_02.csv", "quiet_02"),
    ("First tester (edited)", "data/tester_01_reviewed.csv", None),
)
VERDICTS = ("PASS", "FAIL", "PILOT", "UNDETERMINED")
HUMAN = {
    "FAIL": set("D14 O6 O7".split()),
    "PILOT": set("Q3 Q5 Q7 Q12 Q15 Q21".split()),
    "UNDETERMINED": set("D8 Q4 Q9 O64 O65 O66 O67 O68 O70 O71 I1 I2 I3 I4 I5".split()),
}
HUMAN_DETAILS = {
    "D5": "80 main trials across 8 sections of 10", "D6": "56 help outcomes, 7 in each section",
    "D9": "16 main memory checks in the specified positions", "D11": "4 attention checks",
    "D14": "15 practice rows have the main partner’s metadata", "Q8": "logged event order agrees",
    "Q9": "onset, offset and refresh estimate absent", "Q13": "84 outcome RTs at least 300 ms",
    "Q14": "26 typing rows with 20 accepted entries each", "Q18": "8 end measures in order",
    "O6": "15 practice names differ from the spec", "O7": "15 practice rates differ from the spec",
    "O13": "375 screen-end times in order", "O21": "230 logged RTs", "O22": "132 first-move times",
    "O43": "17 memory RTs", "I1": "onset and offset fields absent", "I2": "same-clock event fields absent",
    "I3": "calibration and frame series absent", "I4": "inspect the response handlers for the exported build",
    "I5": "window dimensions absent",
    "Q2": "logged sequence passed; tester said instructions made sense but felt long",
    "Q5": "tester understood instructions; condition wording still needs comparison",
    "Q7": "tester understood instructions; wrong-answer and blank-answer tests still needed",
    "Q10": "file check passed; tester found the layout simple",
    "Q11": "file check passed; tester found the layout simple",
}


def write(path, lines):
    (ROOT / path).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def load_runs():
    runs = {}
    for title, filename, label in RUNS:
        path = ROOT / filename
        if not path.is_file():
            continue
        session = a7.Session.read(path)
        if not session.rows or a7.event(session.rows[-1]) != "debriefing":
            raise ValueError(f"{filename} does not end at the debrief")
        if label and {row.get("run_label") for row in session.rows} != {label}:
            raise ValueError(f"{filename} does not contain a single {label} run")
        run_kind = "research" if title == "First tester (edited)" else "test"
        runs[title] = (session, {check.property_id: check for check in a7.run_checks(session, run_kind)})
    return runs


def aggregate_cell(property_id, follow_up, verdicts, details):
    verdict = next((key for key, properties in verdicts.items() if property_id in properties), "PASS")
    detail = details.get(property_id)
    if detail is None:
        detail = {"PASS": "private file check passed", "PILOT": "observer notes needed"}.get(verdict, follow_up)
    return f"{verdict}. {detail}"


def cell(value):
    return value.replace("|", "&#124;").replace("\n", " ")


def matrix(runs, pilot):
    smoke = runs["Timing smoke"][1]
    columns = ["Property", *(title for title, _, _ in RUNS), "First tester original (private)"]
    if pilot:
        columns.append("DEMO pilot export")
    columns.append("Follow-up")
    lines = [
        "# Verification matrix", "",
        "Each run column uses the current checker. PASS covers the file criterion. Q4 passed the separate approved-source comparison; each CSV verdict remains UNDETERMINED because a CSV cannot prove what wording was shown. The original and edited first-tester columns are the same session. [Human summary](human_verification.md)", "",
        "The baseline uses the original export and current rules. The first-run verdicts are archived separately. [Original results](first_run.json)", "",
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
    ]
    pilot_details = {
        "Q9": f"{pilot['offsets_outside_tolerance']}/{pilot['fixations_measured']} fixations outside tolerance",
        "I2": f"{pilot['clock_mismatches']}/{pilot['responses_checked']} responses outside clock tolerance",
    } if pilot else {}
    for property_id, reference in smoke.items():
        values = [property_id]
        for title, filename, _ in RUNS:
            if title in runs:
                check = runs[title][1][property_id]
                values.append(f"{check.verdict}. {check.evidence}")
            else:
                values.append(f"UNDETERMINED. Missing `{filename}`.")
        values.append(aggregate_cell(property_id, reference.follow_up, HUMAN, HUMAN_DETAILS))
        if pilot:
            values.append(aggregate_cell(property_id, reference.follow_up, pilot["verdicts"], pilot_details))
        follow_up = reference.follow_up
        second_feedback = {
            "Q2": "Second tester found the task's purpose unclear; review the goal explanation.",
            "Q4": "Second tester found the task's purpose unclear; the responsible page is unconfirmed.",
            "Q5": "Second tester found the task's purpose unclear; check the stated goal.",
            "Q6": "Second tester found the task's purpose unclear; check the reminders.",
            "Q10": "Second tester liked the simple layout.",
            "Q11": "Second tester liked the simple layout.",
            "Q15": "Second tester sometimes struggled to remember two trials back. Check wording and target separately.",
        }.get(property_id)
        if second_feedback:
            follow_up = (follow_up + " " + second_feedback).strip()
        values.append(follow_up or "—")
        lines.append("| " + " | ".join(cell(value) for value in values) + " |")
    return lines


def fixation_summary(session):
    measurements = []
    for start in session.select("fixation"):
        end = session.related(start, "expectation")
        duration = a7.fixation_duration(start, end)
        period = a7.refresh_interval(end)
        late = a7.integer(end.get("late_frames"))
        if duration is not None and period is not None and late is not None:
            measurements.append((a7.trial_number(start), duration, period, late))
    if not measurements:
        return None
    values = [duration for _, duration, _, _ in measurements]
    quartiles = quantiles(values, n=4, method="inclusive") if len(values) > 1 else [values[0]] * 3
    outside = [(trial, value, period) for trial, value, period, _ in measurements if not a7.near(value, 1250, period)]
    return {
        "count": len(values), "median": median(values), "q1": quartiles[0], "q3": quartiles[2],
        "min": min(values), "max": max(values), "period": measurements[0][2],
        "slow": [(trial, value) for trial, value, _ in outside if value > 1250],
        "short": [(trial, value) for trial, value, _ in outside if value < 1250],
        "boundary": sum(abs(abs(value - 1250) - period) < 1e-6 for _, value, period in outside),
        "late": [(trial, count) for trial, _, _, count in measurements if count],
    }


def outcome_summary(session):
    values = [value for row in session.select("outcome") if (value := a7.number(row.get("rt"))) is not None]
    if not values:
        return "—"
    quartiles = quantiles(values, n=4, method="inclusive") if len(values) > 1 else [values[0]] * 3
    return (f"{len(values)} rows, median {median(values):.1f} ms, IQR {quartiles[2] - quartiles[0]:.1f} ms, "
            f"range {min(values):.1f}–{max(values):.1f} ms, {sum(value < 300 for value in values)} below 300 ms")


def conditions():
    path = ROOT / "verification/run_conditions.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def timing_audit(runs, summaries, known):
    lines = [
        "# Timing audit", "",
        "The inter-trial timer is 1250 ms, about 75 frames at 60 Hz. I measure from fixation onset to expectation onset. The tolerance is one sampled refresh interval. A late callback interval exceeds 1.5 refresh periods.", "",
        "| Run | Fixations measured | Refresh estimate | Median | IQR | Min–max | Outside tolerance | Late intervals |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for title, _, _ in RUNS:
        stats = summaries.get(title)
        if stats is None:
            detail = "pre-instrumentation export" if title in runs else "export pending"
            lines.append(f"| {title} ({detail}) | — | — | — | — | — | — | — |")
            continue
        lines.append(f"| {title} | {stats['count']} | {1000 / stats['period']:.2f} Hz | {stats['median']:.3f} ms | "
                     f"{stats['q3'] - stats['q1']:.3f} ms | {stats['min']:.3f}–{stats['max']:.3f} ms | "
                     f"{len(stats['slow']) + len(stats['short'])} | {sum(count for _, count in stats['late'])} |")
    pilot = known.get("Pilot")
    if pilot:
        lines.append(f"| DEMO pilot (aggregate) | {pilot['fixations_measured']} | — | {pilot['median_ms']:.3f} ms | "
                     f"{pilot['iqr_ms']:.3f} ms | {pilot['min_ms']:.3f}–{pilot['max_ms']:.3f} ms | "
                     f"{pilot['offsets_outside_tolerance']} | {pilot['late_intervals']} |")
    lines.append("")
    for title, stats in summaries.items():
        deviations = [f"trial {trial} ({value:.3f} ms)" for trial, value in stats["slow"] + stats["short"]]
        late = [f"trial {trial} ({count})" for trial, count in stats["late"]]
        lines.append(f"- **{title}.** Outside tolerance: {', '.join(deviations) or 'none'}. Late-interval trials: {', '.join(late) or 'none'}.")
        if stats["boundary"]:
            estimates = "estimate" if stats["boundary"] == 1 else "estimates"
            lines.append(f"  The checker flagged {stats['boundary']} duration {estimates} within 0.000001 ms of the tolerance boundary. The counts above retain the checker’s full-precision comparison.")
    lines += ["", "## Quiet and muted-video conditions", ""]
    if environment := known.get("Environment"):
        lines += [environment["evidence"], ""]
    for title in ("Quiet", "Muted video"):
        entry = known.get(title)
        if entry:
            video_link = f" [Video source]({entry['video_source']})" if "video_source" in entry else ""
            lines.append(f"- **{title}.** {entry['evidence']}{video_link}")
        elif title in runs:
            lines.append(f"- **{title}.** The CSV verifies the run label and browser timing. The surrounding application or video state needs separate evidence.")
        else:
            lines.append(f"- **{title}.** Awaiting a completed export and setup evidence.")
    if repeat := known.get("Human quiet repeat"):
        lines.append(f"- **Human quiet repeat.** {repeat['evidence']}")
    if "Human quiet repeat" in summaries:
        stats = summaries["Human quiet repeat"]
        lines += ["", f"The human quiet repeat estimated {1000 / stats['period']:.2f} Hz from startup callbacks. I use that measured interval for its timing checks.", "",
        "That run has one missing response timestamp and five further onset-to-response differences outside the sampled interval. The five differences range from about 8.4 to 11.3 ms, against an 8.4 ms refresh interval. The saved reaction times are present. The CSV doesn’t show why the separate timestamp was missed or whether any delay occurred before the event handler. The slider and keyboard plugins start their timers during setup, while `onset_ms` comes from the first animation-frame callback. That difference in origins can contribute to disagreements, but the file cannot prove the cause of each one. The checker’s FAIL reflects the specified tolerance, and I’ve kept the original values. The human quiet run used Edge, while the automated video run used T3’s Chromium browser, so a comparison also includes browser and response-method differences."]
    if {"Quiet", "Muted video"} <= summaries.keys():
        delta = summaries["Muted video"]["median"] - summaries["Quiet"]["median"]
        comparison_note = known.get("Quiet", {}).get("chart_note", "This comparison describes the two captured sessions.")
        lines += ["", f"The observed median difference (muted video minus quiet) was {delta:+.3f} ms. "
                  f"{comparison_note} [Timing comparison](timing_comparison.html)"]
    lines += [
        "", "## Timing claims and evidence", "",
        "| Evidence bin | Claims |", "| --- | --- |",
        "| Verified from software timestamps | Q9’s estimated fixation duration where both timestamps exist. Q13’s 300 ms minimum in the submitted outcome RTs. O13 screen-end time, O21/O22/O25/O26/O43 recorded response timing, O64–O67 browser event clocks and refresh estimate, and O68 late callback count where logged. |",
        "| Bounded but not verified | Q3’s 400 ms instruction gate, rejection of early outcome keys in Q13, Q13’s 1000 ms continue-prompt request, Q14’s 250 ms lockout and 50 ms completion delay, and Q22’s wait for a valid response. The build configures these rules. The CSV lacks the rejected key events, prompt change, and typing entry timestamps needed for observed distributions. |",
        "| Out of reach without hardware | Physical stimulus and prompt onset and offset, the number of frames actually displayed, and physical stimulus-to-key latency. A photodiode and input measurement would settle these. |",
        "", "### Logged outcome responses", "",
        "These distributions cover submitted responses. Early rejected keys and prompt timing need separate timestamps.", "",
    ]
    for title, (session, _) in runs.items():
        lines.append(f"- **{title}.** {outcome_summary(session)}.")
    lines += ["", "The first tester’s export contains 84 valid outcome RTs and no values below 300 ms. It predates the frame logs, so its fixation and frame-clock claims are UNDETERMINED. [Human verification](human_verification.md)"]
    return lines


def report(runs, pilot):
    lines = [
        "# Assignment 7 report", "",
        "I checked one session of my Feel vs. Not Feel task. The task generates each help schedule at runtime. The DEMO uses the same task structure with the live SONA credit redirect disabled. [Specification](spec.md) · [DEMO setup](experiment/README.md)", "",
        "## What the checks found", "",
        "| Run | PASS | FAIL | PILOT | UNDETERMINED |", "| --- | ---: | ---: | ---: | ---: |",
    ]
    for title, filename, _ in RUNS:
        if title in runs:
            counts = Counter(result.verdict for result in runs[title][1].values())
            lines.append(f"| [{title}]({filename}) | " + " | ".join(str(counts[verdict]) for verdict in VERDICTS) + " |")
        else:
            lines.append(f"| {title} (export pending) | — | — | — | — |")
    lines.append("| [First tester original, private](verification/human_verification.md) | 91 | 3 | 6 | 15 |")
    if pilot:
        lines.append("| DEMO pilot export | " + " | ".join(str(pilot["totals"][key]) for key in VERDICTS) + " |")
    lines += ["",
        "The first tester has all 80 main trials and reaches the debrief. I supplied an edited copy with generic answers and the SONA ID, run ID, and IP columns removed. The review copy also blanks referrer and recorded-at values. It has the original practice metadata issue and two schema failures because the ID column was removed. Both columns describe the same session. [Privacy edits and checks](verification/human_verification.md)", "",
        "The tester hadn’t read the spec. They found the instructions clear but long and the layout simple. They also tried low help without finishing and found the typing effortful. [Pilot notes](verification/pilot_notes.md)", "",
        "The second tester’s quiet repeat also has all 80 trials and ends at the debrief. They hadn’t read the spec. They liked the layout, found the task’s purpose unclear, and sometimes struggled with two-trials-back memory. They used Edge 158.0.0.0 on Windows with other apps closed. The browser measured an estimated 119.05 Hz. [Second tester notes](verification/pilot_notes.md)", "",
        "The human quiet repeat failed Q9, O65, and I2. It had 44 fixation durations outside the calibrated tolerance, one missing response timestamp, and five further response-clock mismatches. These findings are retained in the report. [Quiet-repeat checks](verification/quiet_repeat_checks.json)", "",
    ]
    if pilot:
        lines += [f"The dashboard also had a finished `pilot_03` export with {pilot['rows']} rows and all {pilot['fixations']} main trials. The checker flagged Q9 and I2. Its connection to the reported participant feedback is unverified.", ""]
    lines += [
        "The instrumented smoke run confirmed the browser logs and practice metadata. Q9 flagged 11 of 80 estimated fixation durations. The per-run breakdown, browser timing limits, and complete property matrix are available below. [Timing audit](verification/timing_audit.md) · [Verification matrix](verification/verification_matrix.md)", "",
        "## Fixes and preserved evidence", "",
        "| Commit | What the check found | Result |", "| --- | --- | --- |",
        "| `e44aa2b` | The synthetic truncated-frame fixture originally passed I3 with only one interval. | The checker now compares interval coverage with the measured duration. The fault replay catches the truncated log. |",
        "| `0735594` | D14, O6 and O7 caught the main partner’s fields on 15 practice rows. | All 15 rows carry `Z.I.` and `0.50` in the instrumented smoke run. The original export is in `data/superseded/`. |", "",
        "O20 and O21 were clarified after the first checker run to include the Space and fullscreen fields that jsPsych already exports. The original verdicts and the deliberate faults are preserved. [First run](verification/first_run.json) · [Fault replay](faults/README.md)", "",
        "## Open evidence", "",
        "For D8, the DEMO builds a shuffled schedule before the first trial and reads each main outcome from that schedule. The checker marks the file-only verdict UNDETERMINED because a CSV cannot show how an outcome was chosen. [DEMO source](experiment/experiment.js)", "",
        "Q4 passes the source comparison: my supplied, verified code matches the committed source after normalizing line endings and the final newline. I wrote and reviewed this wording when I built the task. The available copy of the Word file cited earlier doesn’t reproduce its recorded hash, and a CSV can’t prove what each participant saw. [Wording check](verification/wording_review.md) The second tester’s purpose confusion needs review. The quiet repeat’s missing timestamp and clock mismatches remain open. The installed Windows edition is unknown. I tested held Space by hand during development, and the code has safeguards, but there's no separate automated Assignment 7 test. Other control edge cases and the original research plugin version still need checking. [Peer-review responses](spec.md) · [Review notes](reviews/response_draft.md)",
    ]
    return lines


def chart(summaries, note):
    selected = [(title, summaries[title]) for title in ("Quiet", "Muted video")]
    low = min(1250, *(stats["min"] for _, stats in selected)) - 10
    high = max(1250, *(stats["max"] for _, stats in selected)) + 10

    def x(value):
        return 155 + 565 * (value - low) / (high - low)

    marks = [f'<line x1="{x(1250):.2f}" x2="{x(1250):.2f}" y1="26" y2="152" class="target"/>',
             f'<text x="{x(1250):.2f}" y="20" text-anchor="middle">1250 ms target</text>']
    for i, (title, stats) in enumerate(selected):
        y = 59 + i * 60
        marks += [
            f'<text x="8" y="{y + 5}">{escape(title)}</text>',
            f'<line x1="{x(stats["min"]):.2f}" x2="{x(stats["max"]):.2f}" y1="{y}" y2="{y}" class="range"/>',
            f'<rect x="{x(stats["q1"]):.2f}" y="{y-8}" width="{max(x(stats["q3"]) - x(stats["q1"]), 1):.2f}" height="16" class="box"/>',
            f'<circle cx="{x(stats["median"]):.2f}" cy="{y}" r="4.5" class="median"/>',
            f'<text x="155" y="{y + 22}">n={stats["count"]} · median {stats["median"]:.3f} ms · range {stats["min"]:.3f}–{stats["max"]:.3f} ms</text>',
        ]
    return [
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>Fixation timing</title>',
        '<style>body{font-family:var(--font-sans,system-ui);margin:0;color:var(--foreground,#222)}svg{display:block;width:100%;height:155px}text{font-size:13px;fill:currentColor}.range{stroke:var(--chart-1,#284d70);stroke-width:2}.box{fill:var(--chart-1,#284d70);fill-opacity:.4}.median{fill:currentColor}.target{stroke:var(--chart-2,#a94600);stroke-dasharray:4 4}</style>',
        f'<p>Line shows min–max, box shows the middle 50%, and dot shows the median. {escape(note)}</p>',
        '<svg viewBox="0 0 750 155" role="img" aria-label="Quiet and muted-video fixation timing distributions">',
        *marks, '</svg></html>',
    ]


def main():
    runs = load_runs()
    known = conditions()
    pilot = known.get("Pilot")
    summaries = {title: stats for title, (session, _) in runs.items() if (stats := fixation_summary(session)) is not None}
    write("verification/verification_matrix.md", matrix(runs, pilot))
    write("verification/timing_audit.md", timing_audit(runs, summaries, known))
    write("a7_report.md", report(runs, pilot))
    if {"Quiet", "Muted video"} <= summaries.keys():
        note = known.get("Quiet", {}).get("chart_note", "This comparison describes the two captured sessions.")
        write("verification/timing_comparison.html", chart(summaries, note))
    print(f"Wrote report, timing audit, and matrix for {len(runs)} saved exports and the original first-tester summary.")


if __name__ == "__main__":
    main()
