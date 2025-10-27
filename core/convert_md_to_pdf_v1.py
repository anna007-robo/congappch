#Purpose: This converts the .md output files into pdf files. I needed to store in .md to retain formatting
# now had to convert to .pdf before including in the feedback pdf report

#from importall import *
import markdown
from xhtml2pdf import pisa 
from xhtml2pdf.default import DEFAULT_CSS

def convert_md_to_pdf(md_file, pdf_file, font_family='Arial', font_size='12pt'):
    # Convert markdown to HTML
    with open(md_file, 'r') as f:
        html_text = markdown.markdown(f.read())

    # Add custom CSS for font style and size
    custom_css = f"""
    body {{
        font-family: {font_family}, sans-serif;
        font-size: {font_size};
    }}
    """
    # Create a PDF document
    with open(pdf_file, 'wb') as f:
        pisa.CreatePDF(
            html_text, 
            dest=f, 
            default_css=DEFAULT_CSS + custom_css
        )

#commenting indepdent call used for testing
#convert_md_to_pdf("./data/output/feedbackfiles/sample_response_sum.md", "./data/output/feedbackfiles/response_sum.pdf", 'Helvetica', '10pt')