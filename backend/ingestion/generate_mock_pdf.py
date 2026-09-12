from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os

def create_mock_pdf(filepath):
    doc = SimpleDocTemplate(filepath, pagesize=letter)
    styles = getSampleStyleSheet()
    Story = []

    # Title
    Story.append(Paragraph("IS 12345: General Safety Guidelines", styles['Title']))
    Story.append(Spacer(1, 12))

    # Clause 1
    Story.append(Paragraph("Clause 1: Scope", styles['Heading2']))
    Story.append(Paragraph("This standard prescribes the general safety guidelines for all electronic devices manufactured in India. It covers electrical, mechanical, and fire safety requirements to ensure consumer protection.", styles['Normal']))
    Story.append(Spacer(1, 12))

    # Clause 2
    Story.append(Paragraph("Clause 2: Definitions", styles['Heading2']))
    Story.append(Paragraph("For the purpose of this standard, the following definitions shall apply. 'Device' refers to any equipment requiring a power source. 'Hazard' means a potential source of harm.", styles['Normal']))
    Story.append(Spacer(1, 12))
    
    # Page break (simulated by large spacer for simplicity, or just let it flow)
    Story.append(Spacer(1, 400))

    # Clause 3 (Page 2)
    Story.append(Paragraph("Clause 3: General Requirements", styles['Heading2']))
    Story.append(Paragraph("All devices shall be constructed in such a way that they do not present any danger of electric shock. The enclosure must be robust and pass the drop test as specified in Annex A.", styles['Normal']))
    Story.append(Spacer(1, 12))

    doc.build(Story)
    print(f"Mock PDF generated at: {filepath}")

if __name__ == "__main__":
    output_dir = os.path.join(os.path.dirname(__file__), "..", "knowledge_base", "documents")
    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, "mock_is_12345.pdf")
    create_mock_pdf(pdf_path)
