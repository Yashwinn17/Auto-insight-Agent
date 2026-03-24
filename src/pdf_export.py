"""PDF Report Generator — exports research sessions as professional reports."""

from pathlib import Path
from datetime import datetime
from fpdf import FPDF


class ResearchReport(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 16)
        self.cell(0, 10, "AutoInsight Research Report", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.cell(0, 5, f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", align="C", new_x="LMARGIN", new_y="NEXT")
        self.line(10, self.get_y() + 2, 200, self.get_y() + 2)
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"AutoInsight | Page {self.page_no()}/{{nb}}", align="C")


def generate_pdf(messages: list[dict], research_context: str = "") -> str:
    """
    Generate a PDF report from conversation history.

    Args:
        messages: List of {"role": "user"/"assistant", "content": "..."}
        research_context: Research profile context string

    Returns:
        Path to the generated PDF
    """
    Path("exports").mkdir(exist_ok=True)
    filename = f"exports/autoinsight_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

    pdf = ResearchReport()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Research context
    if research_context and "No" not in research_context:
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Research Context", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for line in research_context.split("\n"):
            if line.strip():
                pdf.multi_cell(0, 5, line.strip())
        pdf.ln(5)

    # Conversation
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Research Conversation", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    for msg in messages:
        role = msg.get("role", "unknown")
        content = msg.get("content", "")

        if role == "user":
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(0, 51, 102)
            pdf.cell(0, 6, "ANALYST:", new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(0, 102, 51)
            pdf.cell(0, 6, "AUTOINSIGHT:", new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(0, 0, 0)

        # Clean content for PDF
        clean = content.encode("latin-1", "replace").decode("latin-1")
        pdf.multi_cell(0, 4.5, clean)
        pdf.ln(3)

    # Add charts if they exist
    chart_dir = Path("exports")
    charts = sorted(chart_dir.glob("chart_*.png"))
    if charts:
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Generated Charts", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)
        for chart in charts[-4:]:  # Last 4 charts
            try:
                pdf.image(str(chart), w=180)
                pdf.ln(5)
            except Exception:
                pass

    pdf.output(filename)
    return filename
