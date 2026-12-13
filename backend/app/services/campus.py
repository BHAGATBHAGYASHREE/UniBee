"""Reviewed campus summaries. Link only unchanged entries to the official sources."""

import os, csv, re
from pathlib import Path

BASE = "https://www.itm.edu/school-of-futuretech/"
sample = os.getenv("SEED_SAMPLE", "false").lower() == "true"
itm = not sample and os.getenv("CAMPUS", "itm") == "itm"
synthetic = sample and os.getenv("CAMPUS") == "synthetic"
if synthetic:
    file = Path("knowledge_base/synthetic/campus.csv")
elif sample:
    file = Path("knowledge_base/sample_data/campus.csv")
elif itm:
    file = Path("knowledge_base/itm/futuretech.csv")
else:
    file = None
entries = list(csv.DictReader(file.read_text().splitlines())) if file else []


def source(title, body):
    if itm:
        for row in entries:
            if row["title"] == title and row["body"] == body:
                section = row["section"]
                return dict(
                    url=BASE + ("admission/" if section == "Admissions" else ""),
                    section=section,
                    checked="2026-12-14",
                )
    return {}


def expand_query(query):
    """Give short questions the campus context without supplying an answer."""
    if not itm:
        return query
    if re.search(r"\bfees?\b", query) and not re.search(
        r"hostel|accommodation|transport|application|admission|exam|refund|late|library|scholarship|registration|deposit|mess",
        query,
    ):
        return "B.Tech tuition fees and fee structure " + query
    if re.fullmatch(
        r"(what (are the )?)?(courses|programmes|programs)( are offered)?[ ?!]*", query
    ):
        return "ITM School of FutureTech B.Tech CSE AI courses and specializations"
    return query
