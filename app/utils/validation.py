import re


def validate_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email)


def validate_lead_payload(payload):
    errors = []

    # Read EXACT field names from index.html
    name = payload.get("name", "").strip()
    email = payload.get("email", "").strip()
    company = payload.get("company_name", "").strip()
    website = payload.get("company_website", "").strip()
    industry = payload.get("industry", "").strip()

    if not name:
        errors.append("Name is required.")

    if not email:
        errors.append("Email is required.")
    elif not validate_email(email):
        errors.append("Invalid email format.")

    if not company:
        errors.append("Company name is required.")

    if not website:
        errors.append("Company website is required.")

    lead = {
        "name": name,
        "email": email,
        "company": company,
        "website": website,
        "industry": industry or "Unknown"
    }

    return errors, lead
