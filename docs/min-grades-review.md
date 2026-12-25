# Minimum grades added to scholarship pages (24 December 2026)

Almost every scholarship page showed "Grades needed: Not stated. Check the official page." because the field was filled for only 2 of 224 scholarships. This round reads each official page again and fills the field **only where the page itself states a minimum grade, a degree class, or says plainly that there is none**. Nothing is estimated, converted or copied from similar listings.

## Result

| | Listings |
|---|---|
| Open or undated scholarships in the seed | 217 |
| Official page could be read by the script (plain HTML, more than 800 characters) | 198 |
| Pages whose text states a grade requirement for that scholarship | **41** now filled |
| Already filled before this round | 2 (LUMS NOP, Turkiye Burslari) |
| Still "Not stated" | 174 |

The remaining pages either state no grade at all (many scholarships are awarded on "academic merit" or "an excellent record" with no figure), may keep it in a PDF or an application portal that was not read here, show several different thresholds for several awards on one page, or could not be read by a script (19 pages: blocked, empty or JavaScript-only). For these the row stays honest: not stated. I did not write "no minimum" for them, because a page that says nothing is not a page that says there is none.

## How the values were chosen

1. Each official page was fetched; when the grade rule was not on that page, up to three linked eligibility, requirements or admission pages on the same site were read too.
2. Sentences that mention GPA, CGPA, grade averages, degree classes (first class, 2:1), percentages or "no minimum" were pulled out and read in context. If a figure belonged to another award on the same page (for example a different scholarship or a continuing-award rule), it was left out.
3. Each value is a short plain sentence in our own words, at most 118 characters so it is not cut in the "Can I apply?" box.
4. The values avoid a bare percent sign and "x/y" forms on purpose. The Matcher compares a student's grade with a stated minimum when it can read one figure on one scale. Nearly every page says "or equivalent", so an automatic pass or fail could wrongly exclude someone. These values are shown to the reader and listed in the Scholar Manager as "Minimum grade (as listed)", but the Matcher keeps saying "read the official page", exactly as before. A test enforces this.
5. Corrections apply only where the stored field is still empty, so an admin's own entry is never replaced (`seed/listing_corrections_u6.json`, DATA_FIX_PACK 14).

## The 41 values and where each came from

| Listing | Value shown | Page read |
|---|---|---|
| NL Scholarship at Wageningen University & Research (2027) | GPA of 80 per cent or higher, with a first-class honours bachelor's degree or equivalent | https://www.wur.nl/en/education/master/study-expenses-masters/scholarships |
| NL Scholarship at the University of Twente (2027–28) | Excellent student; the page gives a CGPA of 7.5 (10-point scale) as the guide | https://www.utwente.nl/en/education/scholarship-finder/nl-scholarship-university-of-twente/ |
| VU Fellowship Programme (VUFP) at VU Amsterdam, 2027 | GPA equivalent to a Dutch 8 (Dutch scale 1 to 10), shown with a grading-scale explanation | https://vu.nl/en/education/more-about/incoming-master-scholarships |
| Erasmus Mundus Joint Master in Multilingualism and Cultural Diversity (MultiDiverse), 2027–2029 | Bachelor's average at least equal to German grade 3.0 (satisfactory) | https://www.multidiverse.eu/applications |
| Erasmus Mundus Joint Master in Interdisciplinary Mathematics (InterMaths), 2027 | No fixed minimum grade; the whole academic record is assessed | https://www.intermaths.eu/apply |
| Copenhagen Business School (CBS) Scholarship for Non-EU/EEA Master's Students (September 2027) | No minimum grade point average; applicants are compared on the programme's selection criteria | https://www.cbs.dk/en/study-programmes/master-programmes/application-and-admission |
| TU/e Scholarship for Excellence: Shaping the Future of Microchip Innovation (2027-2028) | GPA of at least 7.5 (10-point scale) on your latest transcript | https://www.tue.nl/en/education/become-a-tue-student/scholarships-and-grants/tue-scholarship-for-excellence-shaping-the-future-of-microchip-innovation |
| Philip Hans Franses Scholarship, Erasmus School of Economics (2027-2028) | Bachelor's average grade of at least 8.0 on the Dutch 1 to 10 scale | https://www.eur.nl/en/ese/education/master/fees-and-scholarships/scholarships-and-grants/philip-hans-franses-scholarship |
| University of Leeds Masters International Excellence Scholarships (September 2027) | Bachelor's degree at 2:1 (Hons) level or equivalent, achieved or predicted | https://www.leeds.ac.uk/scholarship/12/masters-international-excellence-scholarships-2027 |
| Dalhousie University General Entrance Award Application (Fall 2027 Entry) | Typically an 80 per cent average, or 26 predicted or anticipated IB points | https://www.dal.ca/admissions/scholarships-financial-aid/scholarships/future-undergraduate-student-awards.html |
| Imperial College London President's PhD Scholarships (2027-28 Entry) | First-class undergraduate or integrated master's degree, or a distinction in a standalone master's (held or expected) | https://www.imperial.ac.uk/study/fees-and-funding/scholarships-search/presidents-phd-scholarships-20272028.php |
| University of Exeter Excellence Scholarships for Master's Study (Round 1, September 2027) | Equivalent of a UK upper second-class degree (2:1), achieved or expected | https://www.exeter.ac.uk/study/funding/award/?id=5911 |
| Amsterdam Merit Scholarship for MSc Computational Science (University of Amsterdam, September 2027) | Top 10 per cent of graduates; usually a GPA of 3.5 (US 4-point), UK first class, or Dutch 8 or above | https://www.uva.nl/en/masters/masters-programmes/computational-science/scholarships |
| Western University International President's Entrance Scholarships (Undergraduate, 2027-28) | Overall average of at least 90 per cent on all Grade 12U/M courses, or equivalent | https://registrar.uwo.ca/student_finances/scholarships_awards/admission/national_scholarship_program.html |
| Brunel University of London Vice-Chancellor's Postgraduate International Excellence Award 2027/28 (GBP 6,000) | UK 2:1 or above, or an equivalent undergraduate degree | https://www.brunel.ac.uk/scholarships/vice-chancellors-postgraduate-international-excellence-award-terms-and-conditions-202728 |
| SOAS Master's Scholarships: International 2027/28: Over 150 Tuition Fee Waivers of GBP 8,000 for Overseas Students | UK upper second-class (2:1) or international equivalent, as a minimum | https://www.soas.ac.uk/study/student-life/finance/scholarships/soas-masters-scholarships-international |
| Lancaster University Postgraduate International Regional Scholarship 2027 for Pakistan and 11 Other Countries (GBP 10,000) | Average at first-class or 2:1 level in undergraduate studies (or equivalent), achieved or in progress | https://www.lancaster.ac.uk/study/fees-and-funding/scholarships-and-bursaries/postgraduate-international-regional-scholarship/ |
| University of Strathclyde Engineering Dean's International Excellence Award for Masters Study, September 2027 (GBP 9,000 to 12,000) | Usually a UK first-class undergraduate degree or an international equivalent | https://www.strath.ac.uk/studywithus/scholarships/engineeringdeansinternationalexcellenceaward-september2027/ |
| RMIT College of Design and Social Context Student Bursary 2027 (AUD 5,000, International) | Australian-equivalent GPA 2.0, or a 60 per cent average, or ATAR 60 in the qualifying qualification | https://www.rmit.edu.au/scholarships/international-scholarships/college-of-design-and-social-context-student-bursary |
| University of Vaasa International Excellence Scholarship 2027 (EUR 4,000, Master's Programmes) | GPA of at least 4 on the five-point ECTS scale, or equivalent | https://www.uwasa.fi/en/education/apply/general-information-about-applying/financing-your-studies |
| Adelaide University Academic Excellence Scholarship for International Students (50% Tuition) | Overall GPA of at least 6.7 (7.0 scale) or comparable; undergraduates may instead qualify with an ATAR of 99 | https://adelaide.edu.au/study/scholarships/int/adelaide-academic-excellence-scholarship-50/ |
| Adelaide University Merit Scholarship for International Students (15% Tuition, Automatic) | Overall GPA of 4.5 or 5.0 (7.0 scale) or comparable; the figure depends on the qualification used | https://adelaide.edu.au/study/scholarships/int/adelaide-merit-scholarship-15/ |
| UniSQ International Excellence Scholarship 2027 (15% Tuition, 90% Average) | Academic average of at least 90 per cent in prior studies, or ATAR 90 for Australian secondary qualifications | https://www.unisq.edu.au/scholarships/unisqi-international-excellence-scholarship |
| MESPOM Erasmus Mundus Joint Master in Environmental Sciences, Policy and Management: Financial Aid 2027-2029 | GPA of 3.5 or above in a relevant bachelor's degree (the page does not name the scale) | https://mespom.eu/call-applications-2027-2029 |
| Erasmus Mundus Joint Master in Flood Risk Management (FRM) Scholarship, 2027 Intake (EUR 1,400 Monthly, Partner Countries) | Minimum GPA depends on the country where the degree was earned, as set by IHE Delft | https://www.floodriskmaster.org/scholarships |
| Erasmus Mundus Joint Master in Groundwater and Global Change Scholarship, 2027 Intake (EUR 1,400 Monthly, Partner Countries) | Minimum GPA depends on the country where the degree was earned, as set by IHE Delft | https://www.groundwatermaster.eu/scholarships |
| Linköping University International Scholarship for Master's Students, 2027 (Normally 50% Off Tuition) | GPA of at least 3.5 (four-point scale), a first or high second-class degree, or an equivalent average | https://liu.se/en/article/scholarships |
| Carleton University Prestige Scholarships 2027-28: CAD 20,000 to Full Tuition for High School Entrants with a 90% Average | Admission average of 90 per cent or higher by the application deadline of 1 March | https://carleton.ca/awards/awards/scholarships/prestige/ |
| BI Norwegian Business School Master International Scholarship: Full Tuition for up to Two Years, Apply by 1 March 2027 | Overall GPA of at least 4.0 on the ECTS scale (BI converts foreign grades) | https://www.bi.no/en/programmes-and-individual-courses/scholarships/master-of-science-international-scholarship/ |
| Chinese Government Scholarship, High-Level Postgraduate Program (Type B), Wuhan University, year 2027 | Overall GPA of 3.0 (4-point scale), 3.75 (5-point scale) or 75 per cent and above; equivalents accepted | https://admission.whu.edu.cn/info/1251/6032.htm |
| PhD programmes, Fall 2027 (scholarship considered automatically at admission) | Master's: bachelor's CGPA 3.0; regular PhD: also master's CGPA 3.25; direct PhD: bachelor's CGPA 3.5 (4-point scale) | https://www.ku.ac.ae/postgraduate-admissions |
| University of Galway School of Law Global Scholarship (2027) | First-class honours (Grade 1) or equivalent in a Level 8 primary degree | https://www.universityofgalway.ie/business-public-policy-law/school-of-law/courses/postgraduatetaughtcourses/postgraduatescholarships/ |
| University of Glasgow Global Leadership Scholarship (GBP 10,000, Master's September 2027) | Grades equivalent to UK first-class honours | https://www.gla.ac.uk/scholarships/globalleadershipscholarship/ |
| EPOG Erasmus Mundus Joint Master in Economic Policies in the Age of Globalisation: Scholarship, 2027-2029 Cohort | Bachelor's GPA of at least 70 per cent of the maximum on the grading scale | https://www.epog.eu/admission-and-scholarships/admission/ |
| MULTIPHASE Erasmus Mundus Joint Master: EMJM and Consortium Scholarships, 2027 Application Campaign | CGPA equal to or better than 65 per cent of the grading scale maximum | https://multiphase-master.eu/a-programme-for-me/entry-requirements |
| RELIC Erasmus Mundus Joint Master in Responsible Leadership in Cultural and Religious Heritage, 2027–2029 | Final grade equivalent to a UK 2:1, or an average of at least 75 per cent (or equivalent) | https://www.relic-ma.eu/copia-de-degree-policy |
| Erasmus Mundus MSc WAVES: Water Vulnerability Engineering in Spatial Sciences (2027 intake) | CGPA equivalent to first-class or upper second-class division; country-specific rules apply | https://www.msc-waves.eu/ |
| KAUST Fellowship for MS, MS/PhD and PhD (Fall 2027 entry) | Lowest permitted GPA is 3.0 (four-point scale) or equivalent; most admitted students score higher | https://admissions.kaust.edu.sa/info-and-contact/faqs |
| BIM A+ European Master in Building Information Modelling: Consortium Scholarships 2027/28 (Up to EUR 14,000) | No minimum grade; grades count in the ranking | https://bimaplus.org/admission-requirements/ |
| Grinnell College Need-Based Aid for International First-Year Applicants, Fall 2027: Aid Forms Due 15 January 2027 | No minimum GPA or test score; the whole application is read | https://www.grinnell.edu/admission/apply |
| European Master in Law, Data and Artificial Intelligence (EMILDAI), 2027–2029 | Computing stream: 2:2 honours degree or equivalent; law stream: normally 2:1 honours or equivalent | https://emildai.eu/admissions/how-to-apply/ |

## What to check by hand

- Several values say "or equivalent" or "(10-point scale)" as the official page does. They are a pointer to the official wording, not a conversion.
- The Khalifa University entry combines three requirements (master's, regular PhD, direct PhD) from one page.
- Twente's NL Scholarship gives a CGPA figure as a guide to what "an excellent student" means; it is worded that way.
- Pages that changed after 24 December 2026 are not reflected; the sources above are the pages read on that day.


## Scholarships with no stated grade (25 December 2026)

Most official pages give no minimum grade (no figure, several awards with different figures, or an unreadable page). For those
scholarships the "Can I apply?" box no longer prints a "Grades needed: Not stated" row; the row appears only when a value is held.
Nothing else changes: the other rows keep their "Not stated" wording, and the full Eligibility list further down the page still reads
"Minimum marks or GPA: Not specified", so a reader can still see that no grade is known. Tests: `tests/test_min_marks.py`
(`test_the_grades_row_is_hidden_when_no_grade_is_stated_and_shown_when_one_is`, `test_glance_function_leaves_the_grades_row_out_only_when_empty`).
