"""Nationalities that a listing's own official-page text names as eligible (feeds `eligible_countries`).

Each row is (position in seed/opportunities.json, first letters of the title, country codes or "ALL", the exact words
from the listing that state it). build_eligibility.py refuses to write unless that wording really occurs in the
listing, so every value has a quotable source. Anything the text does not state is left out: "non-EU/EEA", lists
that are "on the page", a previous cycle's applicants, or silence all count as not recorded.
"""

ROWS = [
    (0, "Gates Cambridge", "PK IN", "including applicants from Pakistan and India"),
    (7, "HEC Undergraduate", "PK", "A valid Domicile/Local Certificate of Balochistan or Erstwhile FATA"),
    (18, "LUMS National", "PK", "Pakistani students currently in the first year of Intermediate or A-Levels"),
    (19, "Joint Japan", "PK IN", "Pakistan and India are on the official list"),
    (20, "Türkiye Scholarships", "ALL", "Citizens of all countries"),
    (21, "Aga Khan", "PK IN AF BD", "From an eligible country, such as Pakistan, India, Afghanistan or Bangladesh"),
    (40, "NL Scholarship at Wageningen", "IN JP MX ZA VN", "Nationality from a listed country (list on page, e.g. India, Japan, Mexico, South Africa, Vietnam)"),
    (55, "The Master Mind", "ALL", "All nationalities are eligible"),
    (56, "The Inspiring", "ALL", "All nationalities are eligible"),
    (57, "The Science@Leuven", "ALL", "Open to students of all nationalities except Belgian nationals"),
    (60, "Erasmus Mundus Joint Master in Food", "ALL", "Open to all nationalities"),
    (61, "Erasmus Mundus Joint Master in Multilingualism", "ALL", "students from any country around the world"),
    (83, "Erasmus Mundus MSc WAVES", "ALL", "Open to applicants of any nationality"),
    (84, "European Master in Law", "ALL", "All applicants regardless of their nationality are considered for all funding and scholarships"),
    (117, "NUS School of Computing", "ALL", "Open to students from all countries"),
]
