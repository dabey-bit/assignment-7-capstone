"""Verify one-session Cognition.run exports against spec.md using Python 3.10+."""

import argparse
from collections import Counter
import csv
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
from statistics import median
import sys


MEMORY = (3, 7, 15, 18, 23, 26, 35, 38, 43, 48, 53, 57, 63, 66, 75, 78)
ATTENTION = (12, 30, 60, 72)
PARTNERS = {"D.J.": "Benefactor B.png", "M.J.": "Benefactor C.png"}
RATES = {"high": 0.7, "low": 0.3}
TRIAL = {"fixation", "expectation", "emotion_rating", "outcome", "typing_task"}
SLIDER = {"expectation", "emotion_rating", "attention_check", "end_measure"}
SURVEY = {"comprehension_check", "demographics_gender", "demographics_race"}
TIMED_RESPONSE = {"expectation", "emotion_rating", "outcome", "memory_check", "attention_check"}
TIMED_SCREEN = TRIAL | {"memory_check", "attention_check"}
SPACE_RESPONSE = {"outcome", "slider_example", "partner_intro", "section_break"}
RT_EVENTS = SLIDER | SURVEY | SPACE_RESPONSE
END_ITEMS = (
    "strategy_feel", "strategy_detached", "attention_outcomes", "attention_feelings",
    "mental_demand", "effort", "strategy_mental_effort", "strategy_success",
)
END_EVENTS = ["end_intro"] + ["end_measure"] * 8 + [
    "open_ended", "demographics_age", "demographics_gender", "demographics_race", "debriefing",
]
EVENTS = TIMED_SCREEN | SLIDER | SURVEY | set(END_EVENTS) | {
    "preload", "fullscreen", "welcome", "instruction", "slider_example",
    "condition_instruction", "strategy_practice_intro", "partner_intro", "section_break",
}
PLUGINS = {event: "html-keyboard-response" for event in EVENTS}
PLUGINS.update({event: "html-slider-response" for event in SLIDER})
PLUGINS.update({event: "survey-multi-choice" for event in SURVEY})
PLUGINS.update(preload="preload", fullscreen="fullscreen")
STRATEGY = {
    "feel": "Allow yourself to fully experience any emotional reactions you have during the task, while learning about your partner",
    "notfeel": "Approach the task in an objective, detached, unemotional way, while learning about your partner",
}
IGNORE = "Ignore whether your partner helped you, and focus only on the typing task"
HELP_OPTIONS = ("The person completes it for me", "I complete it myself")
GENDERS = {"Woman", "Man", "Non-binary", "Prefer not to say", "Prefer to self-describe"}
RACES = {
    "White / Caucasian", "Black or African American", "Hispanic or Latino/a/x",
    "Asian / Asian American", "Native American / Alaska Native", "Native Hawaiian or Pacific Islander",
    "Middle Eastern or North African", "Prefer not to say", "Other",
}


def blank(value):
    # Cognition.run encodes a Space response as one literal space, which is a value.
    return value is None or value == "" or value.lower() == "null"


def number(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def integer(value):
    result = number(value)
    return int(result) if result is not None and result.is_integer() else None


def flag(value):
    return {"true": True, "false": False}.get(value.lower() if isinstance(value, str) else value)


def obj(value):
    try:
        result = json.loads(value)
    except (TypeError, ValueError):
        return {}
    return result if isinstance(result, dict) else {}


def bounds(value, low, high=math.inf, convert=integer):
    result = convert(value)
    return result is not None and low <= result <= high


def equals(value, expected):
    return expected is not None and number(value) == expected


def event(row):
    return row.get("event")


def practice(row):
    return flag(row.get("is_practice")) is True


def main(row):
    return flag(row.get("is_practice")) is False


def trial_number(row):
    return integer(row.get("trial_number"))


def key(row):
    return flag(row.get("is_practice")), trial_number(row)


def phase(row):
    return row.get("rating_timing") if event(row) == "emotion_rating" else event(row)


def post(row):
    return event(row) == "emotion_rating" and phase(row) == "post"


def answer(outcome):
    return {0: "no", 1: "yes"}.get(outcome)


@dataclass(frozen=True)
class Result:
    property_id: str
    input_file: str
    verdict: str
    criterion: str
    evidence: str
    follow_up: str = ""


class Session:
    def __init__(self, path, columns, rows):
        self.path = path
        self.columns = set(columns)
        self.rows = rows
        self.position = {id(row): i for i, row in enumerate(rows)}
        self.results = []
        self.by_trial = {}
        for row in self.select(TRIAL):
            self.by_trial.setdefault(key(row), []).append(row)

    @classmethod
    def read(cls, path):
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, strict=True)
            columns = reader.fieldnames
            if not columns or not all(columns) or len(set(columns)) != len(columns):
                raise ValueError("CSV needs a header with unique, non-empty column names")
            rows = list(reader)
            if any(None in row or None in row.values() for row in rows):
                raise ValueError("CSV contains a row with a different number of fields than the header")
        return cls(path, columns, rows)

    def select(self, events=None, where=None):
        if isinstance(events, str):
            events = {events}
        return [row for row in self.rows if (events is None or event(row) in events)
                and (where is None or where(row))]

    def related(self, row, screen, previous=False):
        is_practice, trial = key(row)
        if previous and trial is not None:
            trial -= 1
        return self.trial_row(is_practice, trial, screen)

    def trial_row(self, is_practice, trial, screen):
        return next((row for row in self.by_trial.get((is_practice, trial), [])
                     if phase(row) == screen), {})

    def loc(self, rows):
        shown = ", ".join(str(self.position[id(row)] + 1) for row in rows[:8])
        return shown + (", ..." if len(rows) > 8 else "")

    def add(self, pid, verdict, criterion, evidence, follow_up=""):
        self.results.append(Result(pid, self.path.as_posix(), verdict, criterion, evidence, follow_up))

    def assert_(self, pid, passed, criterion, evidence, follow_up=""):
        self.add(pid, "PASS" if passed else "FAIL", criterion, evidence, follow_up)

    def check_rows(self, pid, rows, predicate, criterion, follow_up=""):
        failed = [row for row in rows if not predicate(row)]
        detail = f"{len(rows) - len(failed)}/{len(rows)} rows met the criterion."
        if failed:
            detail += f" Check data rows {self.loc(failed)}."
        if not rows:
            detail += " No applicable rows were exported."
        self.assert_(pid, bool(rows) and not failed, criterion, detail, follow_up)


def main_check_after(session, row, trial):
    trial_rows = session.by_trial.get((False, trial), [])
    return bool(trial_rows) and session.position[id(row)] == session.position[id(trial_rows[-1])] + 1


def check_design(s, run_kind):
    check = s.assert_
    rows = s.rows
    main_trials = s.select(TRIAL, main)
    main_outcome = s.select("outcome", main)
    main_expectation = s.select("expectation", main)
    conditions = {row.get("condition") for row in rows}
    help_levels = {row.get("help_condition") for row in rows}
    s.check_rows("D1", rows, lambda row: len(conditions) == 1 and row.get("condition") in STRATEGY,
                 "One valid emotion condition across all rows.")
    valid_help = len(help_levels) == 1 and bool(help_levels & RATES.keys())
    s.check_rows("D2", main_trials, lambda row: valid_help and equals(row.get("partner_help_rate"), RATES.get(row.get("help_condition"))),
                 "One valid help condition across the file and the corresponding help rate on each main trial row.")
    sources = {row.get("assignment_source") for row in rows}
    allowed = {"random", "url_override"} if run_kind == "test" else {"random"}
    check("D3", len(sources) == 1 and sources <= allowed,
          f"One assignment source for a {run_kind} run, from {', '.join(sorted(allowed))}.",
          f"{len(sources)} distinct assignment source values, {len(sources & allowed)} allowed.",
          "Review the assignment code for independent .5/.5 draws and absence of ID-dependent assignment.")
    partners = {(row.get("partner_name"), row.get("partner_image")) for row in main_trials}
    check("D4", len(partners) == 1 and partners <= PARTNERS.items(),
          "One valid partner initials and image pair on main trial rows.", f"{len(partners)} distinct pairs across {len(main_trials)} rows.",
          "Review the independent identity draw in the source.")
    indices = [trial_number(row) for row in main_expectation]
    wrong_sections = [row for row in main_expectation if trial_number(row) is None
                      or integer(row.get("section_number")) != (trial_number(row) - 1) // 10 + 1]
    check("D5", Counter(indices) == Counter(range(1, 81)) and not wrong_sections,
          "One main expectation row per trial 1–80, with the section given by ceil(trial / 10).",
          f"{len(indices)} rows, {len(set(indices))} distinct indices, {len(wrong_sections)} incorrect sections.")
    counts = Counter(integer(row.get("section_number")) for row in main_outcome)
    helped = Counter(integer(row.get("section_number")) for row in main_outcome if integer(row.get("outcome")) == 1)
    required = {"high": 7, "low": 3}.get(next(iter(help_levels)) if valid_help else None)
    sections_ok = (counts == dict.fromkeys(range(1, 9), 10)
                   and all(integer(row.get("outcome")) in {0, 1} for row in main_outcome)
                   and all(helped[section] == required for section in range(1, 9)))
    section_evidence = f"Help counts by section: {[helped[i] for i in range(1, 9)]}; {len(main_outcome)} outcome rows."
    check("D6", sections_ok, f"Ten binary outcomes per section and {required if required is not None else 'the condition-specific number of'} help outcomes.", section_evidence)
    check("D7", sections_ok, "The exported schedule has the specified per-section counts (D6).", section_evidence,
          "Inspect when the schedule is made and whether the shuffle takes any participant input or constrains run length.")
    s.add("D8", "UNDETERMINED", "Outcomes are read only from the schedule generated before the task.",
          "Exported outcome rows cannot identify the source of the decision.", "Trace the schedule through build_round and outcome_screen.")
    memory = s.select("memory_check", main)
    memory_after = tuple(integer(row.get("after_trial_in_partner")) for row in memory)
    attention = s.select("attention_check")
    attention_after = tuple(integer(row.get("after_trial")) for row in attention)
    check("D9", memory_after == MEMORY and all(
        integer(row.get("memory_check_number")) == i and trial_number(row) == trial
        and integer(row.get("section_number")) == (trial - 1) // 10 + 1
        and integer(row.get("trial_in_section")) == (trial - 1) % 10 + 1 and main_check_after(s, row, trial)
        for i, (row, trial) in enumerate(zip(memory, MEMORY), 1)),
        f"Memory checks 1–16 follow trials {MEMORY} directly and have matching section coordinates.",
        f"Observed after-trial values: {memory_after}.")
    s.check_rows("D10", s.select("memory_check"), lambda row: memory_target(s, row),
                 "Target the preceding trial and derive the correct yes/no answer from its outcome.")
    check("D11", attention_after == ATTENTION and all(
        integer(row.get("check_number")) == i and trial_number(row) == trial
        and integer(row.get("section_number")) == (trial - 1) // 10 + 1
        and integer(row.get("trial_in_section")) == (trial - 1) % 10 + 1 and main_check_after(s, row, trial)
        for i, (row, trial) in enumerate(zip(attention, ATTENTION), 1)),
        f"Attention checks 1–4 immediately follow trials {ATTENTION} and have matching section coordinates.",
        f"Observed after-trial values: {attention_after}.")
    violations = placement_errors(memory_after, attention_after)
    check("D12", not violations, "Allowed positions, distinct check types per trial, and specified three-trial separation.",
          "; ".join(violations) if violations else f"Checked {len(memory_after)} memory and {len(attention_after)} attention positions.")
    probes = {trial_number(row) for row in main_trials if flag(row.get("is_probe")) is True}
    check("D13", probes == set(range(5, 81, 5)) and all(
        trial_number(row) is not None and flag(row.get("is_probe")) is (trial_number(row) % 5 == 0)
        for row in main_trials), "Exactly 16 probes, on every fifth main trial, with matching flags on all trial rows.",
        f"{len(probes)} flagged trial indices; {len(main_trials)} main trial rows.")
    practice_trials = s.select(TRIAL, practice)
    practice_rows = s.select(TRIAL | {"memory_check"}, practice)
    identity_errors = [row for row in practice_rows if row.get("partner_name") != "Z.I."
                       or integer(row.get("partner_slot")) != 0 or integer(row.get("section_number")) != 0]
    practice_trace = [trace_key(row) for row in practice_trials]
    expected_trace = [entry for trial, outcome in enumerate((1, 0, 1, 0), 1)
                      for entry in trial_trace(trial, outcome, trial >= 3, False)]
    check("D14", not identity_errors and practice_trace == expected_trace and
          [integer(row.get("outcome")) for row in s.select("outcome", practice)] == [1, 0, 1, 0]
          and all(trial_number(row) is not None and flag(row.get("is_probe")) is (trial_number(row) >= 3) for row in practice_trials),
          "Z.I. in slot and section 0, practice outcomes 1/0/1/0, typing on 2 and 4, probes on 3 and 4, no fixation.",
          f"{len(identity_errors)}/{len(practice_rows)} practice rows violate partner identity; {len(practice_trace)} trial rows (expected {len(expected_trace)}).")
    history_columns = ("prev_expectation", "prev_outcome", "prev_rpe", "update_from_prev")
    s.check_rows("D15", s.select({"expectation", "outcome"}, main),
                 lambda row: all(blank(row.get(column)) for column in history_columns) if trial_number(row) == 1
                 else equals(row.get("prev_expectation"), number(s.related(row, "expectation", previous=True).get("response"))),
                 "Empty history on main trial 1. Later rows agree with the previous main expectation.")
    check("D16", "sona_id" in s.columns and bool(rows) and len({row.get("sona_id") or "" for row in rows if not blank(row.get("sona_id"))})
          + int(any(blank(row.get("sona_id")) for row in rows)) == 1,
          "One ID value or an empty ID on every row.", f"Checked constancy across {len(rows)} rows; values withheld.",
          "Compare with the launch URL privately and review the code paths that consume the ID.")


def memory_target(s, row):
    after = integer(row.get("after_trial_in_partner"))
    if after is None:
        return False
    target = after - 1
    result = answer(integer(s.trial_row(flag(row.get("is_practice")), target, "outcome").get("outcome")))
    return result is not None and result == row.get("memory_correct_answer") and target == integer(row.get("target_trial_in_partner"))


def placement_errors(memory, attention):
    if not memory or not attention or any(not isinstance(n, int) or n not in range(1, 81) for n in memory + attention):
        return ["Missing or invalid check positions"]
    errors = []
    if any((n - 1) % 10 + 1 in {1, 2, 4, 9} for n in memory):
        errors.append("Memory check at a prohibited section position")
    if any((n - 1) % 10 + 1 in {4, 9} for n in attention):
        errors.append("Attention check at a prohibited section position")
    if any((a - 1) // 10 == (b - 1) // 10 and abs(b - a) < 3 for i, a in enumerate(memory) for b in memory[i + 1:]):
        errors.append("Memory checks less than three trials apart in a section")
    if any(abs(a - b) < 3 for a in attention for b in memory):
        errors.append("Attention and memory checks less than three trials apart")
    if set(attention) & set(memory):
        errors.append("Both check types follow the same trial")
    return errors


def trace_key(row):
    return phase(row), trial_number(row)


def trial_trace(trial, outcome, probe, is_main):
    screens = ["fixation"] if is_main else []
    screens += ["expectation"] + (["pre"] if probe else []) + ["outcome"]
    screens += (["typing_task"] if outcome == 0 else []) + (["post"] if probe else [])
    return [(screen, trial) for screen in screens]


def compare_trace(s, pid, observed, expected, criterion, follow_up=""):
    if observed == expected:
        s.assert_(pid, True, criterion, f"All {len(expected)} event positions matched.", follow_up)
        return
    first = next((i for i, (a, b) in enumerate(zip(observed, expected)) if a != b), min(len(observed), len(expected)))
    s.assert_(pid, False, criterion, f"{len(observed)} events, expected {len(expected)}; first mismatch at event {first + 1}: "
              f"observed {observed[first:first + 1]!r}, expected {expected[first:first + 1]!r}.", follow_up)


def slice_between(s, start, end):
    first = next((i for i, row in enumerate(s.rows) if event(row) == start), -1)
    last = next((i for i, row in enumerate(s.rows) if event(row) == end), -1)
    return s.rows[first + 1:last] if 0 <= first < last else []


def presentation_trace(row):
    if event(row) == "section_break":
        return "section_break", integer(row.get("section_number"))
    if event(row) == "comprehension_check":
        return "comprehension_check", integer(row.get("page"))
    return trace_key(row)


def check_presentation(s):
    opening = [(name, None) for name in ["preload", "fullscreen", "welcome"] + ["instruction"] * 4]
    opening += trial_trace(1, 1, False, False) + [("instruction", None)] + trial_trace(2, 0, False, False)
    opening += [(name, None) for name in ["instruction", "slider_example"] + ["instruction"] * 7
                + ["condition_instruction", "strategy_practice_intro"]]
    opening += trial_trace(3, 1, True, False) + trial_trace(4, 0, True, False)
    opening += [("memory_check", None), ("comprehension_check", 1), ("comprehension_check", 2), ("instruction", None), ("partner_intro", None)]
    open_rows = s.rows[:next((i + 1 for i, row in enumerate(s.rows) if event(row) == "partner_intro"), 0)]
    compare_trace(s, "Q2", [presentation_trace(row) for row in open_rows], opening,
                  "Opening screens, four practice trials and two numbered comprehension pages in the specified sequence.",
                  "Watch the opening through trial 1. Confirm page titles and order where the export uses the shared instruction label.")

    main_trace = []
    for trial in range(1, 81):
        outcome = integer(s.trial_row(False, trial, "outcome").get("outcome"))
        main_trace.extend(trial_trace(trial, outcome, trial % 5 == 0, True))
        if trial in MEMORY:
            main_trace.append(("memory_check", trial))
        if trial in ATTENTION:
            main_trace.append(("attention_check", trial))
        if trial < 80 and trial % 10 == 0:
            main_trace.append(("section_break", trial // 10))
    main_rows = slice_between(s, "partner_intro", "end_intro")
    compare_trace(s, "Q8", [presentation_trace(row) for row in main_rows], main_trace,
                  "Main trial events and intervening checks and breaks in the specified order. See D14/Q2 for practice.")

    first = [event(row) for row in s.rows[:2]]
    full = s.select("fullscreen")
    s.assert_("Q1", first == ["preload", "fullscreen"] and len(full) == 1 and flag(full[0].get("success")) is True,
              "The only full-screen row follows preload and records success=true.",
              f"{len(full)} full-screen rows, {sum(flag(row.get('success')) is True for row in full)} successful; first events {first}.",
              "Test the button and Space separately. Confirm the prompt wording and that the browser actually enters full screen.")
    breaks = [integer(row.get("section_number")) for row in s.select("section_break")]
    for pid, follow_up in [
        ("Q6", "Compare the reminder at strategy practice, final instructions and all seven breaks in both conditions."),
        ("Q17", "Read the break text at a section boundary. Verify the section number, reminder and Space-only continuation."),
    ]:
        s.assert_(pid, breaks == list(range(1, 8)), "Exactly seven section breaks numbered 1–7 in order.",
                  f"Observed section numbers: {breaks}.", follow_up)
    s.check_rows("Q10", s.select("expectation"), lambda row: equals(row.get("slider_start"), 50) and bounds(row.get("response"), 0, 100),
                 "Expectation sliders start at 50 and submit integers from 0 to 100.",
                 "Check the partner name, photo, question, labels, endpoints and one-point steps on screen.")
    s.check_rows("Q11", s.select("emotion_rating"), lambda row: equals(row.get("slider_start"), 0)
                 and bounds(row.get("response"), -100, 100) and phase(row) in {"pre", "post"} and received_help(s, row),
                 "Emotion sliders start at zero. Pre rows omit received_help and post rows agree with their outcome.",
                 "Watch a help probe and a no-help probe. Compare wording, labels, icon and the blank area before the outcome.")
    s.check_rows("Q13", s.select("outcome"), lambda row: bounds(row.get("rt"), 300, convert=number) and row.get("response") == " ",
                 "Every outcome row logs Space and at least 300 ms of response time.",
                 "Check both icons and messages. Press before 300 ms, then around 500 ms on another trial, and wait beyond 1000 ms on a third. Try holding Space from the preceding screen.")
    outcomes = s.select("outcome")
    typing = s.select("typing_task")
    needs_typing = {key(row) for row in outcomes if integer(row.get("outcome")) == 0}
    typing_ok = Counter(key(row) for row in typing) == dict.fromkeys(needs_typing, 1)
    s.assert_("Q14", bool(outcomes) and typing_ok and all(equals(row.get("typing_count"), 20) for row in typing),
              "One typing row with 20 entries per no-help outcome and zero typing rows on help outcomes.",
              f"{len(typing)} typing rows for {len(needs_typing)} no-help trial keys. "
              f"{sum(equals(row.get('typing_count'), 20) for row in typing)} recorded 20 entries.",
              "Try another character, pasted text, a repeated Space, and a fast second entry. Check the cleared field and progress counter.")
    s.check_rows("Q16", s.select("attention_check"), lambda row: equals(row.get("response"), 100),
                 "Every submitted attention response is 100.",
                 "Click below 100 and press Space, then set 100. Verify only the latter advances and the earlier attempt is counted.")
    end_items = tuple(row.get("item") for row in s.select("end_measure"))
    end_rows = s.rows[next((i for i, row in enumerate(s.rows) if event(row) == "end_intro"), len(s.rows)):]
    s.assert_("Q18", end_items == END_ITEMS and [event(row) for row in end_rows] == END_EVENTS,
              "End intro, eight specified slider items in order, then the final questions and debrief.",
              f"{len(end_items)} item rows, {sum(a == b for a, b in zip(end_items, END_ITEMS))} in the expected positions.",
              "Compare the wording and anchors of all eight items, including the condition-specific mental-effort question.")
    opened = s.select("open_ended")
    s.assert_("Q19", len(opened) == 1 and text_value(opened[0].get("emotion_basis")),
              "One open-ended row with a non-blank answer.", f"{len(opened)} rows; {sum(text_value(row.get('emotion_basis')) for row in opened)} non-blank.",
              "Submit blank and whitespace, then text. Check that the warning appears and only text advances.")
    age, gender, race = (s.select(name) for name in ("demographics_age", "demographics_gender", "demographics_race"))
    demographics = (len(age) == len(gender) == len(race) == 1 and text_value(age[0].get("age"))
                    and survey_response(gender[0]) and survey_response(race[0])
                    and optional_text(gender[0], "gender_self_describe", "gender", "Prefer to self-describe")
                    and optional_text(race[0], "race_other_text", "race_ethnicity", "Other"))
    s.assert_("Q20", demographics, "Required age, gender and race responses with allowed options and conditional text.",
              f"Age, gender and race rows: {len(age)}, {len(gender)}, {len(race)}. Response values withheld.",
              "Try Continue with unanswered items. Select both free-text options in a test and verify that typed text is exported.")
    response_events = SLIDER | {"memory_check"}
    required = s.select(response_events)
    s.check_rows("Q22", required, lambda row: not blank(row.get("memory_response" if event(row) == "memory_check" else "response"))
                 and {event(candidate) for candidate in required} == response_events,
                 "All five rating and memory event types exist and carry responses.",
                 "Inspect timeout configuration and wait at each response-screen type to confirm that no response times out.")
    preload = s.select("preload")
    s.assert_("Q23", len(preload) == 1 and event(s.rows[0]) == "preload" and flag(preload[0].get("success")) is True,
              "A single successful preload row precedes all other screens.",
              f"{len(preload)} preload rows, {sum(flag(row.get('success')) is True for row in preload)} successful.",
              "Check the six filenames in the preload list and watch for placeholders or images loading late.")
    for pid, criterion, follow_up in [
        ("Q3", "Instruction pages accept Space only after the 400 ms gate.", "Try a different key, an early tap, a later tap and held Space between two pages."),
        ("Q5", "The strategy page shows the common sentence and the assigned condition paragraph.", "Read both condition versions and compare with Q5."),
        ("Q7", "Comprehension has the specified questions and order and continues without feedback.", "Leave a question unanswered, then submit wrong answers and confirm the task continues without feedback."),
        ("Q12", "Click the slider before Space can submit, including a click at its starting value.", "Press Space before and after clicking at the starting value. Check that the Continue button stays hidden."),
        ("Q15", "The specified memory question accepts only the first button click and gives no feedback.", "Press Space and then click an answer. Check the wording and watch for any timeout or feedback."),
    ]:
        s.add(pid, "PILOT", criterion, "This behavior requires observation or source evidence.", follow_up)
    s.add("Q4", "UNDETERMINED", "Long instructions match the Word document named and hashed in Q4.",
          "No approved reference file matching the specified SHA-256 is available for comparison.",
          "Locate the version referenced in Q4, or document an approved spec change before using a different reference.")
    s.add("Q21", "PILOT", "The final debrief displays the approved details and the research build credits the SONA ID.",
          "The DEMO excludes the live credit redirect. The export can establish screen order, covered by Q18.",
          "Observe the DEMO debrief and verify the live redirect privately against the approved study configuration.")


def text_value(value):
    return not blank(value) and bool(value.strip())


def received_help(s, row):
    if not post(row):
        return blank(row.get("received_help"))
    outcome = integer(s.related(row, "outcome").get("outcome"))
    return outcome in {0, 1} and flag(row.get("received_help")) is (outcome == 1)


def survey_response(row):
    response = obj(row.get("response"))
    if event(row) == "comprehension_check":
        if integer(row.get("page")) == 1:
            return response.keys() == {"comp_help", "comp_nohelp"} and all(
                isinstance(value, str) and value in HELP_OPTIONS for value in response.values())
        return (integer(row.get("page")) == 2 and response.keys() == {"comp_strategy"}
                and response["comp_strategy"] in (*STRATEGY.values(), IGNORE))
    field, options = ("gender", GENDERS) if event(row) == "demographics_gender" else ("race_ethnicity", RACES)
    return response.keys() == {field} and isinstance(response[field], str) and response[field] in options


def optional_text(row, column, field, option):
    chosen = obj(row.get("response")).get(field)
    return chosen == option or blank(row.get(column))


@dataclass(frozen=True)
class Field:
    name: str
    rows: object
    valid: object
    details: str
    may_be_blank: bool = False
    instrumentation: bool = False
    follow_up: str = ""


def any_row(_row):
    return True


def on(*events):
    return lambda row: event(row) in events


def selected(row, n):
    return event(row) == "comprehension_check" and integer(row.get("page")) == n


def later_trial(row):
    return event(row) in {"expectation", "outcome"} and bounds(row.get("trial_number"), 2, 80)


def outcome_or_post(row):
    return event(row) == "outcome" or post(row)


def has_trial_number(row):
    return event(row) in TRIAL or event(row) == "attention_check" or (event(row) == "memory_check" and main(row))


def fixation_end(row):
    return event(row) == "expectation" and main(row)


def from_main_start(session):
    first = next((i for i, row in enumerate(session.rows) if event(row) == "fixation"), len(session.rows))
    return lambda row: session.position[id(row)] >= first


def slide_start(row):
    return 50 if event(row) in {"expectation", "end_measure"} else 0


def copied(s, row, source_screen, source_column, previous=False):
    return number(s.related(row, source_screen, previous).get(source_column))


def difference(above, below):
    return None if above is None or below is None else above - below


def relationship(row, *, after=False):
    return integer(row.get("after_trial_in_partner" if after else "target_trial_in_partner"))


def memory_answer(s, row, after=False):
    return answer(integer(s.trial_row(flag(row.get("is_practice")), relationship(row, after=after), "outcome").get("outcome")))


def output_fields(s, run_kind):
    def numeric(low, high=math.inf, convert=integer):
        return lambda value, _row: bounds(value, low, high, convert)

    def allowed(values):
        return lambda value, _row: value in values

    def relation(get_expected):
        return lambda value, row: equals(value, get_expected(row))

    def text(value, _row):
        return text_value(value)

    def timing(name, rows, description, valid=None):
        return Field(name, rows, valid or numeric(0, convert=number), description, instrumentation=True)

    rt = numeric(0, convert=number)
    binary = numeric(0, 1)
    boolean = lambda value, _row: flag(value) is not None
    all_conditions = {row.get("condition") for row in s.rows}
    all_help = {row.get("help_condition") for row in s.rows}
    valid_sources = {"random", "url_override"} if run_kind == "test" else {"random"}
    p1_score = {integer(row.get("page")): integer(row.get("comprehension_score_p1"))
                for row in s.select("comprehension_check") if selected(row, 1)}.get(1)
    id_values = {None if blank(row.get("sona_id")) else row.get("sona_id") for row in s.rows}
    agents = {row.get("user_agent") for row in s.rows}
    return [
        Field("sona_id", any_row, lambda v, _r: len(id_values) == 1 and (None in id_values or text_value(v)), "All rows, constant text or all empty.", may_be_blank=True),
        Field("condition", any_row, lambda v, _r: len(all_conditions) == 1 and v in STRATEGY, "All rows, one of feel/notfeel, constant."),
        Field("help_condition", any_row, lambda v, _r: len(all_help) == 1 and v in RATES, "All rows, one of high/low, constant."),
        Field("assignment_source", any_row, allowed(valid_sources), f"All rows, one of {', '.join(sorted(valid_sources))} for a {run_kind} run."),
        Field("partner_image", any_row, allowed(PARTNERS.values()), "All rows, Benefactor B.png or Benefactor C.png."),
        Field("partner_name", any_row, lambda v, r: v == "Z.I." if practice(r) else v in PARTNERS, "All rows, Z.I. in practice and D.J. or M.J. otherwise."),
        Field("partner_help_rate", any_row, relation(lambda r: 0.5 if practice(r) else RATES.get(r.get("help_condition"))), "All rows, 0.50 in practice or the assigned 0.30/0.70 in the main task."),
        Field("partner_help_level", on(*TRIAL), lambda v, r: v == "practice" if practice(r) else v in RATES and v == r.get("help_condition"), "Trial rows, practice/high/low matching the partner."),
        Field("partner_slot", on(*(TRIAL | {"memory_check", "attention_check"})), relation(lambda r: 0 if practice(r) else 1), "Trial, memory and attention rows, 0 in practice and 1 otherwise."),
        Field("event", any_row, allowed(EVENTS), "All rows, a spec-defined screen event."),
        Field("trial_type", any_row, lambda v, r: v == PLUGINS.get(event(r)), "All rows, the expected jsPsych plugin name for the event."),
        Field("trial_index", any_row, relation(lambda r: s.position[id(r)]), "All rows, equal to the zero-based row index."),
        Field("time_elapsed", any_row, lambda v, r: bounds(v, 0) and (s.position[id(r)] == 0 or bounds(s.rows[s.position[id(r)] - 1].get("time_elapsed"), 0, integer(v))), "All rows, nonnegative integer milliseconds, non-decreasing."),
        Field("trial_number", has_trial_number, lambda v, r: bounds(v, 1, 4 if practice(r) else 80), "Trial, main memory and attention rows, 1–4 in practice or 1–80 in the main task."),
        Field("trial_in_partner", has_trial_number, relation(trial_number), "Same rows as trial_number, same value."),
        Field("trial_in_section", lambda r: event(r) == "attention_check" or (event(r) == "memory_check" and main(r)), lambda v, r: trial_number(r) is not None and equals(v, (trial_number(r) - 1) % 10 + 1), "Main memory and attention rows, positions 1–10 matching trial_number."),
        Field("section_number", on(*(TRIAL | {"memory_check", "attention_check", "section_break"})), section_value, "Trial, memory, attention and break rows, 0 in practice and 1–8 otherwise, matching trial number when present."),
        Field("is_probe", on(*TRIAL), lambda v, r: trial_number(r) is not None and flag(v) is (trial_number(r) >= 3 if practice(r) else trial_number(r) % 5 == 0), "Trial rows, true only for practice trials 3 and 4 and every fifth main trial."),
        Field("is_practice", on(*(TRIAL | {"memory_check"})), lambda v, r: flag(v) is not None and (flag(v) is (integer(r.get("section_number")) == 0)), "Trial and memory rows, boolean matching section 0 versus sections 1–8."),
        Field("response", on(*(SLIDER | SURVEY | SPACE_RESPONSE)), response_value, "Bounded integers on sliders, one literal space on outcome, slider example, partner intro and breaks, or the defined JSON answer object on survey rows."),
        Field("rt", has_rt, lambda v, r: bounds(v, 300 if event(r) == "outcome" else 0, convert=number), "Sliders, outcomes, surveys, slider example, partner intro, breaks and successful fullscreen. Nonnegative ms, at least 300 ms for outcomes."),
        Field("first_move_rt", on(*SLIDER), lambda v, r: number(r.get("rt")) is not None and bounds(v, 0, number(r.get("rt")), number), "Slider rows, ms between zero and rt."),
        Field("outcome", outcome_or_post, lambda v, r: binary(v, r) and (not post(r) or equals(v, copied(s, r, "outcome", "outcome"))), "Outcome and post-emotion rows, 0/1 and post row agrees with outcome row."),
        Field("expectation", outcome_or_post, relation(lambda r: copied(s, r, "expectation", "response")), "Outcome and post-emotion rows, copied from the trial's expectation response."),
        Field("expectation_rt", on("outcome"), relation(lambda r: copied(s, r, "expectation", "rt")), "Outcome rows, copied from the trial's expectation rt in ms."),
        Field("expectation_first_move_rt", on("outcome"), relation(lambda r: copied(s, r, "expectation", "first_move_rt")), "Outcome rows, copied from the trial's expectation first_move_rt in ms."),
        Field("rpe", outcome_or_post, lambda v, r: bounds(v, -100, 100) and equals(v, rpe(r)), "Outcome and post-emotion rows, outcome × 100 minus expectation."),
        Field("prev_expectation", later_trial, relation(lambda r: copied(s, r, "expectation", "response", True)), "Expectation and outcome except the first trial for each partner. Equal to the previous expectation."),
        Field("prev_outcome", later_trial, relation(lambda r: copied(s, r, "outcome", "outcome", True)), "Expectation and outcome except the first trial for each partner. Equal to the previous outcome."),
        Field("prev_rpe", later_trial, relation(lambda r: copied(s, r, "outcome", "rpe", True)), "Expectation and outcome except the first trial for each partner. Equal to the previous RPE."),
        Field("update_from_prev", later_trial, relation(lambda r: difference(copied(s, r, "expectation", "response"), copied(s, r, "expectation", "response", True))), "Expectation and outcome except the first trial for each partner. Current minus previous expectation."),
        Field("rating_timing", on("emotion_rating"), allowed({"pre", "post"}), "Emotion rows, pre or post."),
        Field("received_help", post, lambda _v, r: received_help(s, r), "Post-emotion rows, boolean matching the trial's outcome."),
        Field("pre_emotion", lambda r: post(r) or (event(r) == "outcome" and flag(r.get("is_probe")) is True), relation(lambda r: copied(s, r, "pre", "response")), "Post-emotion and probe outcome rows, copied from the pre-emotion response."),
        Field("post_emotion", post, relation(lambda r: integer(r.get("response"))), "Post-emotion rows, equal to their response."),
        Field("emotion_change", post, relation(lambda r: difference(integer(r.get("response")), copied(s, r, "pre", "response"))), "Post-emotion rows, post minus pre response."),
        Field("typing_completed", on("typing_task"), lambda v, _r: flag(v) is True, "Typing rows, true."),
        Field("typing_count", on("typing_task"), numeric(20, 20), "Typing rows, integer 20."),
        Field("memory_check_number", on("memory_check"), lambda v, r: equals(v, memory_number(r)), "Memory rows, 0 for practice or the main position's index from 1 to 16."),
        Field("after_trial_in_partner", on("memory_check"), lambda v, r: equals(v, 4 if practice(r) else trial_number(r)) and (practice(r) or integer(v) in MEMORY), "Memory rows, 4 for practice or the corresponding main trial in D9."),
        Field("target_trial_in_partner", on("memory_check"), relation(lambda r: difference(integer(r.get("after_trial_in_partner")), 1)), "Memory rows, one less than after_trial_in_partner."),
        Field("memory_response", on("memory_check"), allowed({"yes", "no"}), "Memory rows, yes or no."),
        Field("memory_rt", on("memory_check"), rt, "Memory rows, nonnegative milliseconds."),
        Field("memory_correct_answer", on("memory_check"), lambda v, r: v is not None and v == memory_answer(s, r), "Memory rows, yes/no recomputed from the target outcome."),
        Field("memory_correct", on("memory_check"), lambda v, r: memory_answer(s, r) is not None and r.get("memory_response") in {"yes", "no"} and flag(v) is (r.get("memory_response") == memory_answer(s, r)), "Memory rows, boolean indicating agreement with the target outcome."),
        Field("matches_one_back", on("memory_check"), lambda v, r: memory_answer(s, r, after=True) is not None and r.get("memory_response") in {"yes", "no"} and flag(v) is (r.get("memory_response") == memory_answer(s, r, after=True)), "Memory rows, boolean indicating agreement with the just-completed outcome."),
        Field("check_number", on("attention_check"), lambda v, r: trial_number(r) in ATTENTION and equals(v, ATTENTION.index(trial_number(r)) + 1), "Attention rows, 1–4 matching the fixed check positions."),
        Field("after_trial", on("attention_check"), lambda v, r: integer(v) in ATTENTION and equals(v, trial_number(r)), "Attention rows, 12, 30, 60 or 72 and matching trial_number."),
        Field("attention_passed", on("attention_check"), lambda v, r: flag(v) is True and equals(r.get("response"), 100), "Attention rows, true with response of 100."),
        Field("attention_failed_attempts", on("attention_check"), numeric(0), "Attention rows, a nonnegative integer."),
        Field("page", on("comprehension_check"), numeric(1, 2), "Comprehension rows, page 1 or 2."),
        Field("comprehension_score_p1", lambda r: selected(r, 1), lambda v, r: survey_response(r) and equals(v, comprehension_one(r)), "Page 1 only, 0–2 and recomputed from the two typing questions."),
        Field("comprehension_score_p2", lambda r: selected(r, 2), lambda v, r: survey_response(r) and STRATEGY.get(r.get("condition")) is not None and equals(v, int(obj(r.get("response")).get("comp_strategy") == STRATEGY[r["condition"]])), "Page 2 only, 1 when the chosen strategy matches assignment and 0 otherwise."),
        Field("strategy_comp_correct_answer", lambda r: selected(r, 2), lambda v, r: v == STRATEGY.get(r.get("condition")), "Page 2 only, assigned reminder core text."),
        Field("chose_ignore_option", lambda r: selected(r, 2), lambda v, r: survey_response(r) and flag(v) is (obj(r.get("response")).get("comp_strategy") == IGNORE), "Page 2 only, true exactly when the ignore option was selected."),
        Field("comprehension_score", lambda r: selected(r, 2), lambda v, r: p1_score is not None and bounds(r.get("comprehension_score_p2"), 0, 1) and bounds(v, 0, 3) and equals(v, p1_score + integer(r.get("comprehension_score_p2"))), "Page 2 only, sum of the two page scores from 0 to 3."),
        Field("item", on("end_measure"), allowed(END_ITEMS), "End-measure rows, one of the eight item names."),
        Field("emotion_basis", on("open_ended"), text, "Open-ended row, nonempty text."),
        Field("age", on("demographics_age"), text, "Age row, nonempty text."),
        Field("gender_self_describe", on("demographics_gender"), lambda _v, r: optional_text(r, "gender_self_describe", "gender", "Prefer to self-describe"), "Gender row only, may be empty and must be empty for other choices.", may_be_blank=True),
        Field("race_other_text", on("demographics_race"), lambda _v, r: optional_text(r, "race_other_text", "race_ethnicity", "Other"), "Race or ethnicity row only, may be empty and must be empty for other choices.", may_be_blank=True),
        Field("success", on("preload", "fullscreen"), boolean, "Preload and fullscreen rows, true or false."),
        Field("slider_start", on(*SLIDER), relation(slide_start), "Slider rows, 50 for expectation/end measures and 0 for emotion/attention."),
        timing("onset_ms", on(*TIMED_SCREEN), "Timed screen rows, finite nonnegative timestamp in ms."),
        timing("response_ms", on(*TIMED_RESPONSE), "Timed single-response rows, finite nonnegative timestamp in ms."),
        timing("offset_ms", fixation_end, "Main expectation rows, finite nonnegative timestamp in ms for the preceding fixation offset."),
        timing("refresh_hz_est", any_row, "All rows, positive finite estimated refresh rate in Hz.", lambda v, _r: number(v) is not None and number(v) > 0),
        timing("late_frames", fixation_end, "Main expectation rows, nonnegative integer count for the preceding fixation.", numeric(0)),
        Field("user_agent", any_row, lambda v, _r: len(agents) == 1 and text_value(v), "All rows, constant nonempty user-agent text.", instrumentation=True, follow_up="Verify its origin and capture point in the deployed build or platform configuration."),
        timing("window_width", from_main_start(s), "From the first fixation row onward, positive integer width in CSS pixels.", numeric(1)),
        timing("window_height", from_main_start(s), "From the first fixation row onward, positive integer height in CSS pixels.", numeric(1)),
    ]


def section_value(value, row):
    if practice(row):
        return equals(value, 0)
    trial = trial_number(row)
    if event(row) == "section_break":
        return bounds(value, 1, 7)
    return trial is not None and bounds(value, 1, 8) and equals(value, (trial - 1) // 10 + 1)


def response_value(value, row):
    label = event(row)
    if label in SURVEY:
        return survey_response(row)
    if label in SPACE_RESPONSE:
        return value == " "
    low, high = {"expectation": (0, 100), "emotion_rating": (-100, 100),
                 "attention_check": (100, 100), "end_measure": (0, 100)}[label]
    return bounds(value, low, high)


def has_rt(row):
    return event(row) in RT_EVENTS or (event(row) == "fullscreen" and flag(row.get("success")) is True)


def memory_number(row):
    if practice(row):
        return 0
    trial = integer(row.get("after_trial_in_partner"))
    return MEMORY.index(trial) + 1 if trial in MEMORY else None


def rpe(row):
    outcome = integer(row.get("outcome"))
    return difference(outcome * 100 if outcome in (0, 1) else None, integer(row.get("expectation")))


def comprehension_one(row):
    response = obj(row.get("response"))
    return int(response.get("comp_help") == HELP_OPTIONS[0]) + int(response.get("comp_nohelp") == HELP_OPTIONS[1])


def check_output(s, run_kind):
    fields = output_fields(s, run_kind)
    assert len(fields) == 71
    for i, field in enumerate(fields, 1):
        pid = f"O{i}"
        criterion = f"{field.name}: {field.details} Empty on all unlisted rows."
        eligible = [row for row in s.rows if field.rows(row)]
        if field.instrumentation and not any(not blank(row.get(field.name)) for row in s.rows):
            s.add(pid, "UNDETERMINED", criterion, f"No values for {field.name} in this export.",
                  f"Add {field.name} to the applicable rows and export an instrumented run.")
            continue
        if field.name not in s.columns:
            s.add(pid, "FAIL", criterion, f"Required column {field.name} is missing.")
            continue
        missing, unexpected, invalid = [], [], []
        for row in s.rows:
            value = row[field.name]
            if field.rows(row):
                if blank(value) and not field.may_be_blank:
                    missing.append(row)
                elif not field.valid(value, row):
                    invalid.append(row)
            elif not blank(value):
                unexpected.append(row)
        detail = f"{len(eligible)} applicable rows."
        for problem, rows in [("Missing", missing), ("Unexpected value outside the listed row types", unexpected), ("Invalid value or relationship", invalid)]:
            if rows:
                detail += f" {problem} on {len(rows)} rows ({s.loc(rows)})."
        if not eligible:
            detail += " No applicable rows were exported."
        s.assert_(pid, bool(eligible) and not (missing or unexpected or invalid), criterion, detail, field.follow_up)


def timing_available(s, pid, columns, criterion):
    missing = [name for name in columns if all(blank(row.get(name)) for row in s.rows)]
    if not missing:
        return True
    s.add(pid, "UNDETERMINED", criterion, f"No data for {', '.join(missing)}.",
          "Record the missing values on the specified rows and export the instrumented run.")
    return False


def intervals(value):
    try:
        items = json.loads(value)
    except (TypeError, ValueError):
        return None
    if not isinstance(items, list) or not items or any(type(v) not in (int, float) for v in items):
        return None
    return items if all(number(value) is not None and value > 0 for value in items) else None


def delta(row, end, start="onset_ms"):
    return difference(number(row.get(end)), number(row.get(start)))


def refresh_interval(row):
    rate = number(row.get("refresh_hz_est"))
    return 1000 / rate if rate is not None and rate > 0 else None


def near(observed, target, tolerance):
    return observed is not None and target is not None and tolerance is not None and abs(observed - target) <= tolerance


def monotonic_screen_onset(s, row, prior):
    onset = number(row.get("onset_ms"))
    if onset is None or onset < 0 or (prior is not None and prior > onset):
        return False
    if event(row) == "fixation":
        expectation = s.related(row, "expectation")
        offset = number(expectation.get("offset_ms"))
        expected = number(expectation.get("onset_ms"))
        return offset is not None and offset > onset and near(offset, expected, 0.001)
    return True


def response_agreement(row):
    elapsed = delta(row, "response_ms")
    rt = number(row.get("memory_rt" if event(row) == "memory_check" else "rt"))
    return elapsed is not None and elapsed >= 0 and near(elapsed, rt, refresh_interval(row))


def fixation_duration(fixation, expectation):
    return difference(number(expectation.get("offset_ms")), number(fixation.get("onset_ms")))


def frame_match(fixation, expectation):
    samples = intervals(expectation.get("frame_intervals_ms"))
    period = refresh_interval(expectation)
    duration = fixation_duration(fixation, expectation)
    count = integer(expectation.get("late_frames"))
    return (samples is not None and period is not None and duration is not None and duration > 0
            and near(sum(samples), duration, period)
            and count == sum(sample > 1.5 * period for sample in samples))


def check_instrumentation(s):
    fixations = s.select("fixation")
    pairs = [(row, s.related(row, "expectation")) for row in fixations]
    duration_columns = ("onset_ms", "offset_ms", "refresh_hz_est")
    duration_criterion = "Software inter-trial duration is 1250 ms ± one observed refresh interval."
    if timing_available(s, "Q9", duration_columns, duration_criterion):
        rows = [row for row, end in pairs if not near(fixation_duration(row, end), 1250, refresh_interval(end))]
        valid = [duration for row, end in pairs if (duration := fixation_duration(row, end)) is not None]
        detail = f"{len(fixations) - len(rows)}/{len(fixations)} fixation rows within tolerance."
        if valid:
            detail += f" Range {min(valid):.3f}–{max(valid):.3f} ms, median {median(valid):.3f} ms."
        if rows:
            detail += f" Check data rows {s.loc(rows)}."
        s.assert_("Q9", bool(fixations) and not rows, duration_criterion, detail,
                  "Review the 1250 ms no-keys configuration and observe the message. A hardware measurement is needed for physical display time.")
    criterion = "Monotonic onset estimates for timed screens. The matching expectation row has the fixation offset and its own onset, which are equal."
    if timing_available(s, "I1", ("onset_ms", "offset_ms"), criterion):
        timed = s.select(TIMED_SCREEN)
        prior = {id(row): number(timed[index - 1].get("onset_ms")) if index else None for index, row in enumerate(timed)}
        s.check_rows("I1", timed, lambda row: monotonic_screen_onset(s, row, prior[id(row)]), criterion,
                     "Review that onsets are logged by each screen's first requestAnimationFrame callback.")
    criterion = "Response follows onset and the interval agrees with rt or memory_rt within one refresh interval."
    if timing_available(s, "I2", ("response_ms", "onset_ms", "refresh_hz_est"), criterion):
        s.check_rows("I2", s.select(TIMED_RESPONSE), response_agreement, criterion,
                     "Review that event.timeStamp and the logged onset share the monotonic clock.")
    criterion = ("One positive refresh estimate recomputed from 60 startup intervals. Per-fixation intervals cover the "
                 "measured duration within one frame and reproduce the late-frame count using the 1.5-frame threshold.")
    if timing_available(s, "I3", (*duration_columns, "late_frames", "frame_intervals_ms", "refresh_samples_ms"), criterion):
        rates = {number(row.get("refresh_hz_est")) for row in s.rows}
        calibration = s.select(where=lambda row: not blank(row.get("refresh_samples_ms")))
        samples = intervals(calibration[0].get("refresh_samples_ms")) if len(calibration) == 1 and event(calibration[0]) == "preload" else None
        valid_rates = (len(rates) == 1 and None not in rates and next(iter(rates)) > 0 and samples is not None
                       and len(samples) == 60 and math.isclose(next(iter(rates)), 1000 / median(samples), rel_tol=1e-6))
        bad = [row for row, end in pairs if not frame_match(row, end)]
        anomalies = [row for row, end in pairs if (integer(end.get("late_frames")) or 0) > 0
                     or not near(fixation_duration(row, end), 1250, refresh_interval(end))]
        evidence = f"{len(fixations) - len(bad)}/{len(fixations)} fixation rows have matching interval coverage and late-frame counts."
        if not valid_rates:
            evidence += " The session refresh estimate does not agree with 60 positive intervals on the preload row."
        if bad:
            evidence += f" Check data rows {s.loc(bad)}."
        if anomalies:
            evidence += " Timing audit trial numbers: " + ", ".join(str(trial_number(row)) for row in anomalies) + "."
        s.assert_("I3", valid_rates and bool(fixations) and not bad, criterion, evidence,
                  "Review the startup refresh-estimate code for the median of 60 consecutive intervals.")
    s.add("I4", "UNDETERMINED", "Response time origins match the declared screen-specific origins.",
          "Values in the file alone cannot identify when the browser handlers started or stopped the clock.",
          "Review the deployed jsPsych version, slider and outcome plugins, and the custom first-move and memory handlers.")
    criterion = "User agent on all rows and one positive window size in CSS pixels from the first fixation onward."
    if timing_available(s, "I5", ("user_agent", "window_width", "window_height"), criterion):
        active = from_main_start(s)
        sizes = {(integer(row.get("window_width")), integer(row.get("window_height"))) for row in s.rows if active(row)}
        s.check_rows("I5", s.rows, lambda row: text_value(row.get("user_agent")) and len(sizes) == 1 and (
            bounds(row.get("window_width"), 1) and bounds(row.get("window_height"), 1) if active(row)
            else blank(row.get("window_width")) and blank(row.get("window_height"))), criterion,
                     "Confirm the metadata were captured at main-task start.")


def run_checks(session, run_kind):
    check_design(session, run_kind)
    check_presentation(session)
    check_output(session, run_kind)
    check_instrumentation(session)
    order = {"D": 0, "Q": 1, "O": 2, "I": 3}
    session.results.sort(key=lambda r: (order[r.property_id[0]], int(r.property_id[1:])))
    return session.results


def write_report(destination, results, sessions, run_kind):
    cells = Counter()
    for session in sessions:
        cell = {(row.get("condition"), row.get("help_condition")) for row in session.rows}
        if len(cell) == 1:
            condition, help_level = next(iter(cell))
            if condition in STRATEGY and help_level in RATES:
                cells[f"{condition}/{help_level}"] += 1
    summary = {name: sum(r.verdict == name for r in results)
               for name in ("PASS", "FAIL", "PILOT", "UNDETERMINED")}
    report = {
        "run_kind": run_kind,
        "summary": summary,
        "design_cells_by_file": {f"{condition}/{help_level}": cells[f"{condition}/{help_level}"]
                                 for condition in STRATEGY for help_level in RATES},
        "checks": [asdict(result) for result in results],
    }
    if destination:
        destination.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def main_cli(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+", help="One complete Cognition.run CSV per session")
    parser.add_argument("--run-kind", choices=("test", "research"), default="test", help="URL overrides are allowed only for test files")
    parser.add_argument("--json", type=Path, help="Write property results and design-cell counts to this JSON file")
    args = parser.parse_args(argv)
    sessions, results = [], []
    try:
        for path in args.files:
            session = Session.read(path)
            sessions.append(session)
            results.extend(run_checks(session, args.run_kind))
        report = write_report(args.json, results, sessions, args.run_kind)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Input or output error: {error}", file=sys.stderr)
        return 2
    for result in results:
        print(f"{result.property_id:>3} {result.verdict:<12} {result.input_file} | {result.evidence}")
        if result.verdict != "PASS":
            print(f"    Expected: {result.criterion}")
        if result.follow_up:
            print(f"    Follow up: {result.follow_up}")
    print("Totals: " + ", ".join(f"{count} {verdict}" for verdict, count in report["summary"].items()))
    print("Design cells (files): " + ", ".join(f"{cell}={count}" for cell, count in report["design_cells_by_file"].items()))
    return int(bool(report["summary"]["FAIL"]))


if __name__ == "__main__":
    sys.exit(main_cli())
