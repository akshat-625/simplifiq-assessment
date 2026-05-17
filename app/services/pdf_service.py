from fpdf import FPDF
from io import BytesIO


class PdfReportService:

    def generate_report(self, lead):

        pdf = FPDF()
        pdf.add_page()

        pdf.set_auto_page_break(
            auto=True,
            margin=15
        )

        company = str(
            lead.get(
                "company_name",
                "Unknown"
            )
        )

        industry = str(
            lead.get(
                "industry",
                "Unknown"
            )
        )

        website = str(
            lead.get(
                "company_website",
                "N/A"
            )
        )

        score = str(
            lead.get(
                "lead_score",
                "N/A"
            )
        )

        insights = lead.get(
            "personalized_insights",
            []
        )

        # =====================
        # HEADER
        # =====================

        pdf.set_font(
            "Helvetica",
            "B",
            22
        )

        pdf.cell(
            180,
            10,
            "SIMPLIFIQ BUSINESS AUDIT"
        )

        pdf.ln(8)

        pdf.set_font(
            "Helvetica",
            "I",
            11
        )

        pdf.cell(
            180,
            8,
            "Personalized Lead Analysis Report"
        )

        pdf.ln(10)

        pdf.line(
            15,
            pdf.get_y(),
            195,
            pdf.get_y()
        )

        pdf.ln(8)

        # =====================
        # COMPANY DETAILS
        # =====================

        pdf.set_font(
            "Helvetica",
            "B",
            15
        )

        pdf.cell(
            180,
            8,
            "COMPANY DETAILS"
        )

        pdf.ln(10)

        details = [

            ("Company", company),

            ("Industry", industry),

            ("Lead Score", score + "/100"),

        ]

        pdf.set_font(
            "Helvetica",
            "",
            12
        )

        for label, value in details:

            pdf.set_font(
                "Helvetica",
                "B",
                12
            )

            pdf.cell(
                40,
                8,
                label + ":"
            )

            pdf.set_font(
                "Helvetica",
                "",
                12
            )

            pdf.cell(
                120,
                8,
                value
            )

            pdf.ln()

        pdf.ln(2)

        pdf.set_font(
            "Helvetica",
            "B",
            12
        )

        pdf.cell(
            40,
            8,
            "Website:"
        )

        pdf.ln()

        pdf.set_font(
            "Helvetica",
            "",
            12
        )

        pdf.multi_cell(
            170,
            8,
            website
        )

        pdf.ln(6)

        pdf.line(
            15,
            pdf.get_y(),
            195,
            pdf.get_y()
        )

        pdf.ln(8)

        # =====================
        # INSIGHTS
        # =====================

        pdf.set_font(
            "Helvetica",
            "B",
            15
        )

        pdf.cell(
            180,
            8,
            "KEY INSIGHTS"
        )

        pdf.ln(10)

        pdf.set_font(
            "Helvetica",
            "",
            12
        )

        for item in insights:

            text = (
                str(item)
                .encode(
                    "ascii",
                    "replace"
                )
                .decode()
            )

            pdf.multi_cell(
                170,
                8,
                "- " + text
            )

            pdf.ln(2)

        pdf.line(
            15,
            pdf.get_y(),
            195,
            pdf.get_y()
        )

        pdf.ln(8)

        # =====================
        # RECOMMENDATIONS
        # =====================

        pdf.set_font(
            "Helvetica",
            "B",
            15
        )

        pdf.cell(
            180,
            8,
            "RECOMMENDATIONS"
        )

        pdf.ln(10)

        recs = [

            "Improve customer engagement",

            "Use AI onboarding",

            "Automate support workflows",

            "Improve lead qualification"

        ]

        pdf.set_font(
            "Helvetica",
            "",
            12
        )

        for r in recs:

            pdf.multi_cell(
                170,
                8,
                "- " + r
            )

            pdf.ln(2)

        pdf.ln(8)

        pdf.line(
            15,
            pdf.get_y(),
            195,
            pdf.get_y()
        )

        pdf.ln(6)

        # =====================
        # FOOTER
        # =====================

        pdf.set_font(
            "Helvetica",
            "I",
            10
        )

        pdf.cell(
            180,
            8,
            "Generated automatically by Simplifiq AI"
        )

        output = BytesIO()

        pdf.output(output)

        output.seek(0)

        return output.read()