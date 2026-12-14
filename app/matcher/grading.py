"""Grades from different systems are never compared with each other. A CGPA is compared only with a CGPA on the same
scale, a percentage only with a percentage. Anything else is "cannot compare"."""
import re

SCALES = {"cgpa4": ("CGPA out of 4", 4.0), "cgpa5": ("CGPA out of 5", 5.0), "cgpa10": ("CGPA out of 10", 10.0), "percentage": ("Percentage", 100.0)}

_PCT = re.compile(r"(\d{2,3}(?:\.\d+)?)\s*(?:%|percent\b)", re.I)
_OF = re.compile(r"(\d(?:\.\d+)?)\s*(?:/|out of|on a)\s*(4|5|10)(?:\.0)?\b", re.I)


def valid_grade(scale, value):
    """True when `value` is a number inside the range of `scale`."""
    if scale not in SCALES:
        return False
    try:
        v = float(value)
    except (TypeError, ValueError):
        return False
    return 0 <= v <= SCALES[scale][1]


def parse_minimum(text):
    """The one minimum grade a scholarship's free text states, as (scale, value), or None when the text is missing,
    states several different minimums, or names no scale. Conservative on purpose: a wrong guess would wrongly
    exclude or include a student."""
    text = text or ""
    found = {("percentage", float(m.group(1))) for m in _PCT.finditer(text)}
    for m in _OF.finditer(text):
        found.add((f"cgpa{m.group(2)}", float(m.group(1))))
    if len(found) != 1:
        return None
    scale, value = next(iter(found))
    return (scale, value) if valid_grade(scale, value) else None


def compare(student_scale, student_value, minimum):
    """'pass', 'fail' or 'unknown'. Unknown when there is no stated minimum or the scales differ."""
    if not minimum or student_scale not in SCALES or student_value in (None, ""):
        return "unknown"
    scale, value = minimum
    if scale != student_scale:
        return "unknown"
    return "pass" if float(student_value) >= value else "fail"
