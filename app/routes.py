import logging

from flask import Blueprint, jsonify, flash, redirect, render_template, request, url_for

from .services.enrichment_service import LeadEnrichmentService
from .services.email_service import EmailService
from .services.pdf_service import PdfReportService
from .utils.validation import validate_lead_payload

bp = Blueprint("lead", __name__)
logger = logging.getLogger(__name__)


enrichment_service = LeadEnrichmentService()
pdf_service = PdfReportService()
email_service = EmailService()


def _build_personalized_insights(lead: dict[str, str]) -> list[str]:
    insights: list[str] = []

    company_title = lead.get("company_title")

    if not company_title or company_title == "Unknown Company":
        company_title = (
            lead.get("company")
            or lead.get("company_name")
            or "the company"
        )

    industry = lead.get("industry", "Unknown")
    lead_score = lead.get("lead_score", "N/A")
    website = (
        lead.get("website_url")
        or lead.get("company_website")
        or lead.get("website")
        or ""
    )

    insights.append(
        f"{company_title} appears to operate in the {industry} space."
    )

    insights.append(
        f"Lead score evaluated at {lead_score} for prioritization."
    )

    if website:
        insights.append(
            "Website metadata was available for enrichment and review."
        )
    else:
        insights.append(
            "No website metadata was available, so enrichment used safe defaults."
        )

    return insights


@bp.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@bp.route("/leads", methods=["POST"])
def create_lead():
    return submit_lead()


@bp.route("/submit", methods=["POST"])
def submit_lead():
    payload = request.form.to_dict(flat=True)
    logger.info("Received lead submission for %s", payload.get("email", "unknown"))

    try:
        errors, lead = validate_lead_payload(payload)
        if errors:
            logger.warning("Validation failed for submission: %s", errors)
            if request.accept_mimetypes.best == "application/json":
                return jsonify({"errors": errors}), 400

            for error in errors:
                flash(error, "error")
            return redirect(url_for("lead.index"))

        lead = {
            "name": lead["name"],
            "email": lead["email"],
            "company_name": lead["company"],
            "company_website": lead["website"],
            "industry": lead["industry"],
            "company": lead["company"],
            "website": lead["website"],
        }

        logger.info("Valid submission received for company=%s", lead["company"])

        enriched_lead = enrichment_service.enrich(lead)
        logger.info(
            "Company enrichment completed for company=%s title=%s",
            lead["company"],
            enriched_lead.get("company_title", "Unknown Company"),
        )

        enriched_lead["personalized_insights"] = _build_personalized_insights(enriched_lead)
        logger.info("Generated %d personalized insights", len(enriched_lead["personalized_insights"]))

        pdf_bytes = pdf_service.generate_report(enriched_lead)
        logger.info("PDF report generated for company=%s", lead["company"])

        sent, email_error = email_service.send_lead_summary(enriched_lead, pdf_bytes)
        if not sent:
            logger.error("Email delivery failed for company=%s: %s", lead["company"], email_error)
            if request.accept_mimetypes.best == "application/json":
                return jsonify({"errors": [email_error or "Unable to send email."]}), 502

            flash(email_error or "Unable to send email.", "error")
            return redirect(url_for("lead.index"))

        logger.info("Lead workflow completed successfully for company=%s", lead["company"])

        if request.accept_mimetypes.best == "application/json":
            return jsonify({
                "message": "Lead submitted successfully.",
                "insights": enriched_lead["personalized_insights"],
            }), 200

        flash("Lead submitted successfully.", "success")
        return redirect(url_for("lead.index"))

    except Exception as exc:
        logger.exception("Unexpected error during lead submission")

        print("\n====================")
        print("REAL ERROR:")
        print(str(exc))
        print("====================\n")

        flash(f"Unexpected error: {str(exc)}", "error")
        return redirect(url_for("lead.index"))
