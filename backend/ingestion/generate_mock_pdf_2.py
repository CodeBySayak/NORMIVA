from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os

def create_mock_pdf_2(filepath):
    doc = SimpleDocTemplate(filepath, pagesize=letter)
    styles = getSampleStyleSheet()
    Story = []

    # Title
    Story.append(Paragraph("IS 98765: Quality Standards for Steel Pipes", styles['Title']))
    Story.append(Spacer(1, 12))

    # Clause 1
    Story.append(Paragraph("Clause 1: Dimensions", styles['Heading2']))
    Story.append(Paragraph("All steel pipes must adhere to strict dimensional tolerances. The outer diameter shall not deviate by more than 1%.", styles['Normal']))
    Story.append(Spacer(1, 12))

    # Clause 2
    Story.append(Paragraph("Clause 2: Material Composition", styles['Heading2']))
    Story.append(Paragraph("The carbon content of the steel must not exceed 0.25% by mass. High carbon levels can lead to brittleness under extreme pressure.", styles['Normal']))
    Story.append(Spacer(1, 12))
    
    # Page break (simulated by large spacer for simplicity)
    Story.append(Spacer(1, 400))

    # Clause 3 (Page 2)
    Story.append(Paragraph("Clause 3: Pressure Testing", styles['Heading2']))
    Story.append(Paragraph("Each pipe shall be subjected to a hydrostatic pressure test. It must withstand a minimum of 50 bar for 10 minutes without leakage.", styles['Normal']))
    Story.append(Spacer(1, 12))

    doc.build(Story)
    print(f"Mock PDF 2 generated at: {filepath}")

if __name__ == "__main__":
    output_dir = os.path.join(os.path.dirname(__file__), "..", "knowledge_base", "documents")
    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, "mock_is_98765.pdf")
    create_mock_pdf_2(pdf_path)
