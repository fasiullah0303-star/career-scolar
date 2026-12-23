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
    (40, "NL Scholarship at Wageningen", "IN JP MX ZA VN", "Mexico, Peru and the United States. Asia: India, Japan, Malaysia, Singapore, South Korea, Taiwan, Thailand and Vietnam. Oceania: Australia and New Zealand. Also Turkey, South Africa"),
    (55, "The Master Mind", "ALL", "open to every nationality except Russian"),
    (56, "The Inspiring", "ALL", "Open to all nationalities"),
    (57, "The Science@Leuven", "ALL", "students of any nationality except Belgian nationals"),
    (60, "Erasmus Mundus Joint Master in Food", "ALL", "takes up to 30 students a year from any country"),
    (61, "Erasmus Mundus Joint Master in Multilingualism", "ALL", "All nationalities may apply"),
    (83, "Erasmus Mundus MSc WAVES", "ALL", "says any nationality may apply"),
    (84, "European Master in Law", "ALL", "all applicants are considered for all funding whatever their nationality"),
    (117, "NUS School of Computing", "ALL", "Open to students from all countries"),
]
