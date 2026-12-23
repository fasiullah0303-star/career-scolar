# Batch 2 content review: rewritten listings

Drafted 21-23 December 2026 from the official pages of each listing, using the live-site export as the "before". **Nothing here is live.** Text is in `seed/listing_corrections_u3.json` (applied at startup only where the stored value still equals the exported one; admin edits are never overwritten; DATA_FIX_PACK 11).

Rules: facts only from official pages, in our own words (no copied passages), "not stated" where a page is silent, conflicts between pages are shown, no e-mail addresses. Listings marked UNVERIFIED could not be re-read (the site blocks automated access): they keep only the facts the old text already had, restructured and with boilerplate removed.

| # | Listing | Words before | Words after | Note |
|---|---|---|---|---|
| 1 | Clarendon Scholarships 2027–28, University of Oxford | 229 | 732 | UNVERIFIED. The official page https://www.ox.ac.uk/clarendon (and every other www.ox.ac.uk page tried, including /admissions/graduate/courses and /admissions/graduate/fees-and-funding) returns a Cloudflare "Just a moment..." challenge to curl and a 403 to WebF |
| 3 | Erasmus Mundus Master's in Journalism, Media and Globalisation 2027–2029 | 187 | 1359 |  |
| 4 | Euroculture Erasmus Mundus Joint Master 2027–2029 | 176 | 1503 |  |
| 5 | GLOCAL Erasmus Mundus Master: Global Markets, Local Creativities 2027–2029 | 204 | 1442 |  |
| 16 | Postdoctoral Researcher (m/f/d) | Developmental Biology | 188 | 910 |  |
| 17 | Postdoctoral Fellow in Zinc Water Chemistry and NobleChem Effects on the Degrada | 168 | 816 | Verified from the PSI job page (fetched with a plain curl, no browser UA; the Mozilla-style UA used by ft.py gets a 403 from PSI). Source deadline 4 January 2027 matches deadline_date. The Refline application link on the page (apply.refline.ch/673278/4017) ret |
| 18 | PostDoctoral researcher in Geometry (Reference: 2416) | 183 | 920 |  |
| 20 | Senior Scientist for Data Analytics at the Competence Centre Scientific Computin | 228 | 966 |  |
| 22 | Assistant Professor In Ultra-Low Latency Hybrid Neuromorphic Photonics | 189 | 1100 | DEADLINE: The vacancy page for TU/e advert 2026/716 shows two different dates. The header of the page says "Apply no later than: 31-01-2027". The recruitment text in the body says "at the latest on Friday, the 8th of January, 24:00h CET, 2027". The listing kee |
| 24 | Research Engineer, Department of Electrical and Information Technology (Lund Uni | 198 | 965 |  |
| 28 | NL Scholarship at Radboud University (2027–28) | 201 | 1108 |  |
| 29 | NL Scholarship at the University of Groningen (2027–28) | 162 | 1071 |  |
| 31 | VU Fellowship Programme (VUFP) at VU Amsterdam, 2027 | 195 | 1385 |  |
| 32 | NL Scholarship at Utrecht University (master's, 2027) | 176 | 1114 |  |
| 33 | USEQIP 2027: Undergraduate School on Experimental Quantum Information Processing | 195 | 1211 |  |
| 40 | Postdoctoral researcher in data science (provenance), CNRS LIG Grenoble | 169 | 937 |  |
| 42 | Postdoctoral Researcher in Biodiversity Economics | 188 | 910 |  |
| 50 | Erasmus Mundus Joint Master in Multilingualism and Cultural Diversity (MultiDive | 230 | 1462 |  |
| 51 | Erasmus Mundus Master in Infectious Diseases and One Health (IDOHNext), 2027–202 | 182 | 1475 |  |
| 55 | Law and Gender, Intersectionality and Diversity (LAWGID) Erasmus Mundus Joint Ma | 175 | 1471 |  |
| 56 | Aalto University Excellence Scholarship (master's admission, autumn 2027) | 230 | 1435 |  |
| 59 | Chalmers scholarships for fee-paying master's students (2027 admission round) | 163 | 1324 |  |
| 63 | HZDR Summer Student Program 2027 | 182 | 1343 |  |
| 68 | Erasmus Mundus Master in Quantum Technologies and Engineering (QuanTEEM), 2027–2 | 189 | 1076 |  |
| 69 | Erasmus Mundus Joint Master in Marine Biotechnology (JMPMB), 2027/28 | 161 | 1605 |  |
| 70 | Erasmus Mundus Joint Master in Advanced Microscopy with Artificial Intelligence  | 176 | 1361 |  |
| 72 | European Master in Law, Data and Artificial Intelligence (EMILDAI), 2027–2029 | 204 | 1401 |  |
| 74 | Lecturer in Plant Science | 175 | 1179 |  |
| 77 | Research Associate/Fellow in Condensed Matter Theory (Fixed Term) | 170 | 1039 |  |
| 87 | Open Postdoc Positions in the Many-Body Open Quantum Systems (MB-OpenQS) Unit | 200 | 674 | UNVERIFIED. The official OIST pages (oist.jp careers page and groups.oist.jp unit pages) return a 'Client Challenge' bot-protection page to plain HTTP clients, so the posting text could not be re-read. No new facts were added: the rewrite only restructures fac |
| 93 | CYBERSURE Erasmus Mundus Master in Cybersecurity and Assurance | 251 | 1598 |  |
| 94 | LASCALA Erasmus Mundus Joint Master in Large Scale Accelerators and Lasers, 2027 | 223 | 1262 |  |
| 98 | UTRIP: University of Tokyo Research Internship Program (2027) | 203 | 1501 |  |
| 99 | OIST Research Internship (Fall 2027 round) | 226 | 1201 |  |
| 101 | NUS School of Computing Summer Research Internship 2027 | 166 | 1014 |  |
| 102 | Kupcinet-Getz International Summer Program (2027) | 190 | 1042 |  |
| 104 | RIKEN R-CCS International HPC Computational Science Internship Program 2027 (Ter | 195 | 1235 |  |
| 105 | Assistant Professor - Genotype-to-Phenotype Biology (Canada Impact+ Emerging Lea | 162 | 1142 |  |
| 106 | Lecturer in Medical Science (Academic Level B) | 166 | 619 | UNVERIFIED. The official ANU page (jobs.anu.edu.au) is behind an AWS WAF bot challenge (HTTP 202, x-amzn-waf-action: challenge, empty body); srcall/106.txt is empty and no other official copy of the advertisement could be read. The text only restates and restr |
| 107 | Postdoctoral Researcher, Abdulla Unit | 171 | 905 | DEADLINE: the official page does not give a hard closing date. It says review starts 1 January 2027, applications must be complete before 11:59 pm on 28 February 2027 for guaranteed consideration, and that the application deadline is 'until all positions are f |
| 109 | Postdoctoral Fellowship in History (Davis Center, Harvard University) | 182 | 1061 |  |
| 111 | University of Osaka International Summer Program (ISP) 2027 | 217 | 1242 |  |
| 113 | UNESCO internship programme (all sectors and bureaus) | 218 | 1029 |  |
| 114 | Ernst Mach Grant for Studying at an Austrian University of Applied Sciences (Fac | 215 | 1275 |  |
| 115 | Geneva Graduate Institute financial aid and PhD funding (September 2027 entry) | 256 | 1580 |  |
| 116 | Tuition grants, Master in Business and Finance (MRes), 2027/2028 | 220 | 1213 |  |
| 121 | Mechanical Engineer (ESO, advert 2026_0079) | 187 | 1025 |  |
| 124 | Vice-Chancellor's International Scholarships Scheme | 258 | 1212 |  |
| 125 | ANSO-CAS-TWAS/UNESCO PhD Scholarship | 244 | 1505 |  |
| 126 | Call for Applications, Postgraduate Diploma Programme (2027-2028) | 183 | 1176 |  |
| 127 | ICTP/IAEA Sandwich Training Education Programme (STEP) | 216 | 1126 |  |
| 128 | Training and Research in Italian Laboratories (TRIL) | 221 | 1215 |  |
| 131 | CSC Scholarship (High-level Postgraduate Program), Jiangnan University, 2027 int | 183 | 1234 |  |
| 134 | Research Fellow in Atomic-Scale Simulation in Planetary Cores | 184 | 1047 |  |
| 135 | Lecturer in Architecture (Teaching and Scholarship) | 163 | 1095 |  |
| 142 | Assistant Professor - Integrated Circuits and Systems | 160 | 1266 |  |
| 145 | Amgen Scholars Program, The University of Tokyo (2027) | 195 | 1398 |  |
| 148 | MPIA Summer Internship 2027 | 199 | 1250 |  |
| 191 | Biozentrum Basel MSc Physics of Life Scholarship (Fall 2027 Admission) | 577 | 1074 |  |
| 193 | University of Guelph Dr. Franco J. Vaccarino President's Scholarship (Internatio | 591 | 1034 | NOTE (not a deadline change): scholarship page says two awards for Fall 2027; award-database page (E1186) says 1 award of $42,500 ($8,250/yr x 4 + $9,500 summer RA stipend). Both pages give 8 March (application) and 15 March (references). Shown as a conflict i |
| 198 | Postdoctoral Researcher in European Hard Security and Conflict Studies, Leiden U | 796 | 1175 |  |
| 200 | Postdoctoral Researcher in Transnational Retirement across Portugal and Brazil,  | 681 | 1123 |  |
| 210 | Postdoctoral Researcher: Leadership, AI and the Future of Work, Vrije Universite | 693 | 1099 |  |
| 216 | Bath Global Excellence Scholarship (Taught Master's, September 2027) | 607 | 1056 |  |
| 220 | Postdoc in Fluid Dynamics and Soft Matter: On-Chip FRET Imaging of LNP Self-Asse | 709 | 1034 | DEADLINE: The vacancy page (utwentecareers.nl, vacancy 2660) shows "Deadline 18 Jan 2027" in its key-takeaways box, but the application text says "before January 19, 2027". deadline_date stays 2027-01-18; both statements are shown in important_dates and faq. |
| 229 | University of Waterloo Faculty of Science International Student Scholarships (Un | 542 | 1126 |  |
| 234 | PhD: AI for Early Detection of Cardiometabolic Diseases Using Oral Health Data,  | 795 | 1276 |  |
| 253 | TUM Waiver Scholarship for High-Achieving Master's Students from Non-EU Countrie | 774 | 1401 |  |
| 256 | Post-Doctoral Fellow in Public International Law in the Middle East, Lund Univer | 719 | 1148 |  |
| 258 | Postdoc in Developmental Pragmatics (3 Years, ERC Project IRIS), Lund University | 690 | 1089 |  |
| 269 | Postdoctoral Position in Neuro-Symbolic Explainability of Graph Neural Networks, | 696 | 921 |  |
| 301 | Lancaster University Postgraduate International Early Acceptance Scholarship 202 | 523 | 1083 |  |
| 317 | Professor of Theatre Specialising in Artistic Practice, Malmo Theatre Academy, L | 676 | 1059 |  |
| 320 | ISTA Graduate School PhD Programme, 2027 Intake (Fully Funded, EUR 3,053 to 3,67 | 771 | 1554 |  |
| 331 | Max Planck Institute for Behavioral Economics Student Internship, Bonn (Summer S | 650 | 1047 | DEADLINE: The internship page (econ.mpg.de/10833/Internships-Science) still lists standing deadlines (31 December for the next summer semester, 30 June for winter) with no year. But the institute's vacancies page (econ.mpg.de/en/vacancies, also /100935/career) |
| 368 | University of Wollongong University Excellence Scholarship for International Und | 591 | 1323 | NOTE: no deadline in the source (rolling, automatic consideration). Page eligibility list still says 'enrol ... in 2026' while table says commencement 2027 and note says offers from 12 June 2026 for 2027 and beyond; text uses the 2027 wording and mentions the  |
