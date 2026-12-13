"""Shared helpers for batch builders 07+ (batches 01-06 keep their own copies so their output never changes).
Every text value is stored stripped, because the admin form strips whitespace on save and the round-trip test would otherwise fail."""
VERIFIED = "2026-12-13T00:00:00Z"
PUB_NOTE = "Added and checked on 13 December 2026. The official page does not show its own publication date."
VISA = "Not specified by the official source."


def base(**kw):
    d = {"status": "published", "verification_status": "verified", "last_verified_at": VERIFIED,
         "published_date": "2026-12-13", "published_note": PUB_NOTE, "international_eligible": "yes"}
    d.update(kw)
    return {k: (v.strip() if isinstance(v, str) else v) for k, v in d.items()}


def faq(pairs):
    return "\n".join(f"Q: {q}\nA: {a}" for q, a in pairs)


def bullets(rows):
    return "\n".join("- " + r for r in rows)


def steps(rows):
    return "\n".join(f"{i}. {r}" for i, r in enumerate(rows, 1))


def acad_job(*, slug, url, title, org, city, cat, qual, exp, emp, salary, summary, paras, org_info, req, docs, how, dates,
             lang, deadline, deadline_note, notes, meta_title, meta_desc, tips, deadline_text, degree_q, degree_a, contract_a,
             extra_faq=(), country="NL", org_type="university", visa_line=VISA, apply_a=None, salary_known=True):
    """One university vacancy. Everything printed comes from the official advert named in `url`."""
    reqs = list(req) + ["The advert gives no nationality restriction. Visa and work-permit sponsorship: " + visa_line]
    pairs = [("Can Pakistani applicants apply?", "The advert does not restrict applications by nationality. Visa sponsorship is " + ("not specified by the official source." if visa_line == VISA else "described as follows: " + visa_line)),
             ("What is the salary?", (salary + ".") if salary_known else "The vacancy page does not state a salary. Not specified by the official source."),
             ("What is the deadline?", deadline_text),
             (degree_q, degree_a),
             ("How long is the contract?", contract_a),
             ("How do I apply?", apply_a or "Use the application button on the official vacancy page and upload the documents the advert lists.")]
    pairs += list(extra_faq)
    return base(
        kind="job", slug=slug, title=title, organization=org, organization_type=org_type, country_code=country, city=city,
        job_category=cat, qualification=qual, experience_level=exp, employment_types=emp,
        salary_text=(salary if salary_known else ""), salary_verified=(1 if salary_known else 0), summary=summary, overview="\n\n".join(paras), organization_info=org_info,
        eligibility=bullets(reqs), required_documents=bullets(docs), application_procedure=steps(how), important_dates=dates,
        language_details=lang, official_source_url=url, application_url=url, deadline_date=deadline, deadline_note=deadline_note,
        verification_notes=notes, meta_title=meta_title, meta_description=meta_desc,
        applicant_notes=bullets(list(tips) + ["Visa and work-permit sponsorship: " + visa_line]), faq=faq(pairs))
