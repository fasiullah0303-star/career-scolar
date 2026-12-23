# Deduplication review: repeated text removed from listings

Prepared 23 December 2026 on top of the batch 1-3 rewrites. **Nothing here is live until merged.** Corrections are in `seed/listing_corrections_u5.json` (DATA_FIX_PACK 13); they apply only where the stored value still equals the value shown as `old`, so admin edits are never overwritten.

## Measure
Share of each listing's body words that sit in sentences (6+ words) found in four or more listings.

| | Before | After |
|---|---|---|
| Median listing | 1.2% | 0.8% |
| Listings above 10% | 68 | 14 |
| Listings above 15% | 43 | 0 |
| Listings above 40% | 27 (Inria) | 0 |

## Step 1: filler lines removed (no new facts added)

Rows changed outside the rewritten set: {'faq': 36, 'important_dates': 33, 'eligibility': 29, 'applicant_notes': 46}. Removed: the line "Visa and work-permit sponsorship: Not specified by the official source." (83 listings), the Inria diversity-policy line, "Closing date: Not specified by the official source.", "No closing time or time zone is stated.", the second sentence "Visa sponsorship is not specified..." in FAQ answers, and FAQ items whose whole answer was "not specified" (only when at least four real questions remain).

## Step 2: 57 template-heavy listings rewritten from their official pages
Inria (28), Lund (9), Canterbury (6) and 14 others (placeholder documents or template openings). Each organisation text now describes the specific team, department or project.

| # | Listing | Note |
|---|---|---|
| 9001 | Assistant Professor, Finance (Tenure Track) | UNVERIFIED. The official vacancy page https://www.aalto.fi/en/open-positions/assistant-professor-finance returns HTTP 403 / 'Access denied' (also via WebFetch and in srcall/9001.txt), so no new facts about the post could be checke |
| 9002 | Associate Coordination Officer (P-2), UNESCO Communications and Public | UNVERIFIED: the official UNESCO Careers page (https://careers.unesco.org/job/Paris-Associate-Coordination-Officer/1378967857/) returns no job text; it only says "Applications to this position are closed." The apply link says "This |
| 9003 | DESY Theory Group Fellowship (early-career theoretical particle physic | Verified from the DESY theory positions page (theory-hamburg.desy.de/positions/index_eng.html) plus the linked online application form (ias.desy.de/pls/apex/f?p=182:1:0), saved in src_extra/9003.txt. Deadline matches deadline_date |
| 9004 | Erasmus Mundus Joint Master in International Humanitarian Action (NOHA | DEADLINE: The Erasmus Mundus grant deadline on the NOHA masters page is 15 December 2026, 23:59 GMT, which matches deadline_date, but today (23 December 2026) it has passed. The same page gives 1 April 2027 as the central deadline |
| 9005 | European Master in Migration and Intercultural Relations (EMMIR), Edit | DEADLINE: the application page (notice of 21 December 2026) says the scholarship and non-fee-paying deadline of 20 December 2026, 23:59 CET, has already passed. Fee-paying self-funded places stay open until assigned or 15 July 202 |
| 9006 | Faculty Positions in Mathematics (Assistant Professor) | DEADLINE: 15 December 2026 is stated as the full-consideration date (MathJobs deadline field 2026/12/15 23:59:59, no zone). The same page says the job is listed until 22 March 2027, so later applications are not ruled out. deadlin |
| 9007 | Fellowship in the Society of Fellows in the Humanities (Ref. 537376),  | The HKU careers page itself (jobs.hku.hk/en/job/537376/...) returns 404 (srcall/9007.txt is the 404 page). Facts come from the Society's official call-for-applications page https://www.sof.arts.hku.hk/call-for-applications (2027-2 |
| 336 | Master Internship in Active Learning for Foundational PDE Surrogates,  |  |
| 332 | Master's Internship in Signal Processing of Brain-Computer Interface ( |  |
| 376 | Master's Internship on Collaborative 3D Sketching in Augmented Reality |  |
| 340 | Master Internship on Dictionary Learning for Density Fitting and Patte |  |
| 338 | Research Internship on Fitness Landscapes of Tree-Search Heuristics, I | UNVERIFIED. The official Inria vacancy page https://jobs.inria.fr/public/classic/en/offres/2026-10525 (and the /fr/ version) returned 'Sorry, the page that you want to access cannot be found' on 23 Dec 2026, and srcall/338.txt hol |
| 337 | Research Internship in Gray-Box Tunneling for Multi-Objective Combinat | UNVERIFIED. The official page https://jobs.inria.fr/public/classic/en/offres/2026-10556 (and the /fr/ version) returns 'Sorry, the page that you want to access cannot be found' (HTTP 200 with an error body); srcall/337.txt holds o |
| 334 | Master's Internship in Machine Learning for Interactive Visualization  |  |
| 333 | Internship on Neural-Network Methods for Hybrid Mechanistic Models of  |  |
| 379 | Master's Internship on Nonlinear Subspaces Learning for Gaussian Proce |  |
| 377 | Master's Internship on Real-Time CT-to-X-Ray Registration for Image-Gu |  |
| 375 | Internship on Self-Supervised Learning to Predict Clinical Measurement |  |
| 339 | Internship in Automated Quality Assessment of Brain MRI Scans (SynthQC |  |
| 335 | Master Internship in Uncertainty-Aware Video Processing for Structural | DEADLINE. The Inria page (https://jobs.inria.fr/public/classic/en/offres/2026-10649), fetched 23 Dec 2026, says 'Deadline to apply : 2027-01-31', while the listing's deadline_date is 2026-12-31. important_dates and the FAQ state 3 |
| 378 | Master's Internship on Universal Brain MRI Segmentation from Foetus to |  |
| 373 | Research Internship on World Models for Networking, Inria Saclay (Pala |  |
| 259 | PhD Position in Action Detection for Improving Autism Diagnosis, Inria |  |
| 264 | PhD Position in Digital Quantum Simulation for Gauge Theories and Quan | UNVERIFIED. The official Inria vacancy page https://jobs.inria.fr/public/classic/en/offres/2026-10777 (and the /fr/ version) returned 'page cannot be found' on 23 Dec 2026, and srcall/264.txt holds only that error page. The offer  |
| 261 | PhD Position in Foundation Models for Plant-Insect Interactions from V |  |
| 260 | PhD Position in Semantic Communications for People Re-Identification,  |  |
| 262 | PhD Position in Synthetic Network Traffic Generation for Intrusion Det |  |
| 267 | PhD Position in Transitional Visualizations of Molecules, Inria AVIZ ( |  |
| 266 | PhD Position in Visualizing Plausibility and Bias of Data for a Geogra |  |
| 271 | Postdoctoral Position in Causal Inference and Digital Twins for Adjuva |  |
| 265 | Postdoctoral Position in Digital Quantum Simulation for Gauge Theories | UNVERIFIED (job facts): the Inria offer page for 2026-10778 (https://jobs.inria.fr/public/classic/en/offres/2026-10778) returns "page not found" in both the English and French versions on 23 December 2026, and the fetched source f |
| 268 | Postdoctoral Position in a Knowledge Graph for Natural Pest Regulation | Note: the page states 'Gross Salary: 2927 EUR per month' (the old listing said no salary was stated); the new text gives it. Deadline 4 January 2027 matches deadline_date. |
| 273 | Postdoctoral Position in Particle Picking in 2D Cryo-Electron Microsco |  |
| 270 | Postdoctoral Position in Safe Hybrid RL-MPC Control for Deformable Obj |  |
| 272 | Postdoctoral Position in Low-Complexity Implicit Neural Representation |  |
| 9008 | KFUPM Scholarship (full scholarship for MS Thesis-Based and PhD progra | DEADLINE: The CGIS apply page lists the MS (Thesis-Based) and PhD application window as 1 November 2026 to 15 December 2026 with status Closed. This matches deadline_date (15 Dec 2026); the call has now closed (today 23 Dec 2026). |
| 307 | Assistant Professor in Industrial Electrical Engineering with a Focus  |  |
| 308 | Assistant Professor in Logistics and Supply Chain Management with a Fo |  |
| 313 | Assistant Researcher in Computational Biology with a Focus on Precisio | DEADLINE: the Lund vacancy page (lu.varbi.com jobID 994895) shows "Last application date 15.Feb.2027", and Lund's job list (lu.varbi.com/en/) shows 2027-02-15 for this post. The listing's deadline_date is 2027-01-07 (not changed). |
| 279 | PhD in Sociology of Law: Civil Islam and Non-Coercive Governance, Lund | No deadline conflict: Varbi page (lu.varbi.com jobID 980250) shows Last application date 31.Jan.2027, published 16.Oct.2026, reference PA2026/2994. Salary field reads 'Monthly salary' with no amount. Contact names/e-mails on the p |
| 276 | PhD in Sociology of Law: Islamic Ethics and Administrative Reform in C |  |
| 278 | PhD in Sociology of Law: Securitisation of Religion in Hybrid Regimes, | Checked against vacancy page (srcall/278.txt) plus extra official pages saved in src_extra/278.txt (NORCA MINARET page, Sociology of Law news item, department research-plan guidance PDF, PhD handbook). No deadline conflict: last a |
| 312 | Postdoctoral Position in Electrical Engineering on Joint Communication | Verified against lu.varbi.com jobID 994269 (last application date 05.Jan.2027, matches deadline_date; job list also shows 2027-01-05). Extra context pages: wasp-sweden.org/about-us and the EIT department page (Swedish) saved in sr |
| 310 | Senior Lecturer in Communications Engineering with a Focus on Communic | No deadline conflict: Varbi page (lu.varbi.com jobID 983590) shows Last application date 10.Jan.2027, published 26.Oct.2026, reference PA2026/3083. Salary field reads 'Monthly' with no amount. Extra page read: LTH 'To apply for ac |
| 311 | Senior Lecturer in Medical Bioinformatics with a Specialization in Com |  |
| 9009 | Postdoctoral Researcher (f/m/d) Algorithm-Hardware Co-Design for Real- | UNVERIFIED: the official KIT posting (https://jobs.pse.kit.edu/en/jobs/171034/...) returns HTTP 404 "The requested publication is not available"; the older www.pse.kit.edu job-offer address says "Contents no longer available". src |
| 9010 | Purdue Summer Undergraduate Research Fellowship (SURF) 2027 | DEADLINE: the listing's deadline_date 2026-12-15 is only the INTERNATIONAL (J-1 sponsorship) deadline. The Purdue pages (prospectiveSURFApplicants, SURF home/application page, FAQ) give a separate PRIORITY deadline of 15 January 2 |
| 9011 | Research Associate in Deep Learning for Population genomics and biodiv | DEADLINE: closing date 20 December 2026 (Sunday), matching deadline_date, has passed (today 23 Dec 2026). The University's own vacancy URLs (cam.ac.uk/jobs/...pf51895, jobs.cam.ac.uk) now return 404 / 'vacancy may have closed', an |
| 9012 | Staff Scientist, Aalto University Rotor Laboratory | UNVERIFIED. The official vacancy page https://www.aalto.fi/en/open-positions/staff-scientist-1 returns HTTP 403 / 'Access denied' (also via WebFetch and in srcall/9012.txt), so no new facts about the post could be checked. Post fa |
| 9013 | Technician, School of Medicine (Cardiff University) | UNVERIFIED: the official Cardiff vacancy page (https://cardiffuniweb.eploy.net/vacancies/944/technician.html) answers "Vacancy not found ... this vacancy may have expired" (HTTP 410), /vacancies/944 gives 404, and the first page o |
| 9014 | University Assistant/Associate Professor in Artificial Intelligence an | UNVERIFIED: the official vacancy page https://www.cam.ac.uk/jobs/university-assistantassociate-professor-in-artificial-intelligence-and-machine-learning-nr49860 now returns 404 (page removed after the 15 Dec 2026 close), srcall/90 |
| 168 | Lecturer in Tourism Marketing (Management, Marketing & Tourism), Unive | Closing date matches deadline_date (14 Feb 2027). Source conflict shown in the text: advert body says midnight NZ time, job-details box says 'Closes on 14 Feb 2027 23:55'. The old note said only 'midnight'. Reference 34262, posted |
| 173 | Lecturer or Senior Lecturer in Cognitive Psychology, University of Can |  |
| 171 | Lecturer or Senior Lecturer in Developmental Psychology, University of | Checked against the Canterbury advert (srcall/171.txt) plus the two linked position descriptions and the School web page (src_extra/171.txt). DEADLINE: the advert text gives 24 January 2027 midnight NZ time; the Job Details panel  |
| 170 | Lecturer or Senior Lecturer in Forensic Psychology, University of Cant | SALARY (not a deadline conflict): the live Canterbury advert (jobs.canterbury.ac.nz job 33849, fetched 23 Dec 2026) gives Lecturer $97,006 - $117,024 and Senior Lecturer $123,174 - $154,300. The earlier downloaded copy (srcall/170 |
| 169 | Lecturer or Senior Lecturer in Industrial Product Design (two posts),  | Closing date matches deadline_date (14 Feb 2027). Source conflicts shown in the text: (1) advert body says midnight NZ time, job-details box says 23:55; (2) the advert asks for a PhD for Lecturer to Senior Lecturer ranks and a Mas |
| 172 | Lecturer or Senior Lecturer in Information Systems, University of Cant |  |
