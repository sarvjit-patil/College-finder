"""
cap_parser.py — Core PDF parsing library for CAP Round College Analyzer.

Exposed API:
  extract_courses_from_pdf(pdf_source)  → list[str]
  parse_colleges_for_course(pdf_source, selected_course) → pd.DataFrame
"""

import re
import pymupdf as fitz
import pandas as pd

# ── Category Code Pattern ──────────────────────────────────────────────────────
# Matches: GOPEN, GSC, GST, GOBC, GSEBC, LOPEN, LSC, EWS, PWDR-OBC, DEF-SC…
_CAT_PATTERN = re.compile(
    r'^(GOPEN|LOPEN|EWS|LEWS|TFWS|NRI|JK|'
    r'PWDR?-?[A-Z0-9]+|DEF-?[A-Z0-9]*|MI[A-Z0-9]*|'
    r'G[A-Z0-9]{1,6}|L[A-Z0-9]{1,6})$'
)

# ── Category → Friendly Label ──────────────────────────────────────────────────
CATEGORY_LABELS = {
    "GOPEN":    "Open (General)",
    "GSC":      "SC (Scheduled Caste)",
    "GST":      "ST (Scheduled Tribe)",
    "GNTA":     "NT-A",
    "GNTB":     "NT-B",
    "GNTC":     "NT-C",
    "GNTD":     "NT-D",
    "GOBC":     "OBC",
    "GSEBC":    "SEBC / EBC",
    "GSBC":     "SBC",
    "LOPEN":    "Ladies — Open",
    "LSC":      "Ladies — SC",
    "LST":      "Ladies — ST",
    "LNTA":     "Ladies — NT-A",
    "LNTB":     "Ladies — NT-B",
    "LNTC":     "Ladies — NT-C",
    "LNTD":     "Ladies — NT-D",
    "LOBC":     "Ladies — OBC",
    "LSEBC":    "Ladies — SEBC",
    "EWS":      "EWS",
    "LEWS":     "Ladies — EWS",
    "TFWS":     "Tuition Fee Waiver (TFWS)",
    "PWDOPEN":  "PWD — Open",
    "PWDR-OBC": "PWD — OBC",
    "PWDR-SC":  "PWD — SC",
    "PWDR-ST":  "PWD — ST",
    "PWDR-SEBC":"PWD — SEBC",
    "NRI":      "NRI",
}

# ── District Map ───────────────────────────────────────────────────────────────
_DISTRICT_KEYWORDS = {
    "Amravati": "Amravati", "Yavatmal": "Yavatmal", "Nagpur": "Nagpur",
    "Pune": "Pune", "Mumbai": "Mumbai", "Andheri": "Mumbai",
    "Thane": "Thane", "Nashik": "Nashik", "Aurangabad": "CSN",
    "Sambhajinagar": "CSN", "Kolhapur": "Kolhapur",
    "Sangli": "Sangli", "Satara": "Satara", "Solapur": "Solapur",
    "Nanded": "Nanded", "Latur": "Latur", "Osmanabad": "Dharashiv",
    "Dharashiv": "Dharashiv", "Jalgaon": "Jalgaon", "Dhule": "Dhule",
    "Nandurbar": "Nandurbar", "Ahmednagar": "Ahilyanagar",
    "Beed": "Beed", "Hingoli": "Hingoli", "Parbhani": "Parbhani",
    "Washim": "Washim", "Akola": "Akola", "Buldhana": "Buldhana",
    "Raigad": "Raigad", "Ratnagiri": "Ratnagiri", "Sindhudurg": "Sindhudurg",
    "Chandrapur": "Chandrapur", "Gadchiroli": "Gadchiroli", "Gondia": "Gondia",
    "Wardha": "Wardha", "Bhandara": "Bhandara", "Shegaon": "Buldhana",
    "Karad": "Satara", "Ichalkaranji": "Kolhapur", "Miraj": "Sangli",
    "Shirpur": "Dhule", "Baramati": "Pune", "Pandharpur": "Solapur",
    "Sholapur": "Solapur", "Vasai": "Palghar", "Palghar": "Palghar",
    "Badlapur": "Thane", "Navi Mumbai": "Thane", "Khopoli": "Raigad",
    "Panvel": "Raigad", "Loni": "Ahilyanagar",
    "VJTI": "Mumbai", "COEP": "Pune",
}


def _get_district(college_name: str) -> str:
    for kw, dist in _DISTRICT_KEYWORDS.items():
        if kw in college_name:
            return dist
    return "Other"


def _open_pdf(pdf_source) -> fitz.Document:
    if isinstance(pdf_source, (bytes, bytearray)):
        return fitz.open(stream=pdf_source, filetype="pdf")
    return fitz.open(pdf_source)


def _parse_choice_code(code: str) -> tuple:
    if len(code) <= 9:
        return code[:4], code
    return code[:5], code


def _extract_all_categories(block_words: list, course_y: float, stage1_word) -> dict:
    """
    Extract ALL category names and their Stage-I cutoff percentages using
    x-center coordinate alignment.

    Returns: {category_code: percentage_float}
    """
    if stage1_word is None or course_y is None:
        return {}

    y_s1 = stage1_word[1]

    # Category header words sit between course name row and Stage-I label
    cat_words = [
        w for w in block_words
        if course_y + 8 <= w[1] <= y_s1 - 3 and _CAT_PATTERN.match(w[4])
    ]
    if not cat_words:
        return {}

    # Stage-I percentages are within ~22px below the Stage-I label y position
    pct_words = []
    for w in block_words:
        if y_s1 - 3 <= w[1] <= y_s1 + 22:
            m = re.search(r'\(([\d.]+)%\)', w[4])
            if m:
                pct_words.append((w, float(m.group(1))))

    if not pct_words:
        return {}

    # Pair each category with the horizontally nearest percentage
    result = {}
    for cw in cat_words:
        cxc = (cw[0] + cw[2]) / 2
        best = min(pct_words, key=lambda p: abs((p[0][0] + p[0][2]) / 2 - cxc))
        if abs((best[0][0] + best[0][2]) / 2 - cxc) < 45:
            result[cw[4]] = best[1]

    return result


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def extract_courses_from_pdf(pdf_source) -> list:
    """Fast scan — returns sorted list of unique course names."""
    doc = _open_pdf(pdf_source)
    courses = set()
    for p in range(len(doc)):
        for m in re.finditer(r"Course Name\s*:\s*\n?(.+)", doc[p].get_text()):
            name = m.group(1).strip()
            if name:
                courses.add(name)
    doc.close()
    return sorted(courses)


def parse_colleges_for_course(pdf_source, selected_course: str) -> pd.DataFrame:
    """
    Coordinate-based extraction for one course.

    Returns DataFrame:
      Rank, College Name, Choice Code, GOPEN, College Type, District,
      PDF Page, Categories (dict: {category_code → percentage_float})
    """
    doc = _open_pdf(pdf_source)
    records = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        words = page.get_text("words")
        if not words:
            continue

        cc_indices = [
            idx for idx in range(len(words) - 1)
            if words[idx][4] == "Choice" and words[idx + 1][4] == "Code"
        ]
        if not cc_indices:
            continue

        for i, idx in enumerate(cc_indices):
            # ── Choice code number ────────────────────────────────────────────
            choice_code = next(
                (w[4] for w in words[idx: idx + 10]
                 if w[4].isdigit() and len(w[4]) >= 8),
                None
            )
            if not choice_code:
                continue

            college_code, choice_code = _parse_choice_code(choice_code)

            # ── College name (backward lookup) ────────────────────────────────
            prev_idx = cc_indices[i - 1] if i > 0 else 0
            cs_idx = next(
                (k for k in range(idx - 1, prev_idx - 1, -1)
                 if words[k][4] == college_code),
                max(prev_idx, idx - 15)
            )
            block_end = cc_indices[i + 1] if i < len(cc_indices) - 1 else len(words)
            block_words = words[cs_idx:block_end]

            cn_words = sorted(words[cs_idx:idx], key=lambda w: (w[1], w[0]))
            college_name = re.sub(
                r"^\d{4,5}\s*", "", " ".join(w[4] for w in cn_words)
            ).strip()

            # ── Course name ───────────────────────────────────────────────────
            course_name = ""
            course_y = None
            for j, w in enumerate(block_words):
                if (w[4] == "Course" and j < len(block_words) - 1
                        and block_words[j + 1][4] == "Name"):
                    course_y = w[1]
                    sl = sorted(
                        [bw for bw in block_words
                         if abs(bw[1] - course_y) < 3 and bw[0] > w[0]],
                        key=lambda bw: bw[0]
                    )
                    course_name = " ".join(
                        bw[4] for bw in sl if bw[4] not in ("Name", ":")
                    )
                    break

            if selected_course.lower() not in course_name.lower():
                continue

            # ── Stage-I word ──────────────────────────────────────────────────
            s1w = next(
                (w for w in block_words if re.search(r"Stage.*I", w[4], re.I)),
                None
            )

            # ── All category cutoffs ──────────────────────────────────────────
            cats = _extract_all_categories(block_words, course_y, s1w)
            gopen_pct = cats.get("GOPEN")

            # ── College type & district ───────────────────────────────────────
            is_govt = any(
                t in college_name
                for t in ["Government", "Govt", "COEP", "VJTI", "NIT ", "IIT "]
            )
            records.append({
                "College Name": college_name,
                "Choice Code": choice_code,
                "GOPEN": gopen_pct,
                "College Type": "Government" if is_govt else "Private",
                "District": _get_district(college_name),
                "PDF Page": page_num + 1,
                "Categories": cats,
            })

    doc.close()

    if not records:
        return pd.DataFrame(
            columns=["Rank", "College Name", "Choice Code", "GOPEN",
                     "College Type", "District", "PDF Page", "Categories"]
        )

    df = pd.DataFrame(records)
    df = df.dropna(subset=["GOPEN"])
    df = df.sort_values("GOPEN", ascending=False).reset_index(drop=True)
    df.insert(0, "Rank", range(1, len(df) + 1))
    return df
