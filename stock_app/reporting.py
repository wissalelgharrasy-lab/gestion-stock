import pandas as pd
from fpdf import FPDF
import io
import database as db
import tempfile

def export_to_excel():
    """Returns Excel file bytes"""
    products = db.get_products()
    transactions = db.get_transactions()
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        products.to_excel(writer, sheet_name='Stock', index=False)
        transactions.to_excel(writer, sheet_name='Transactions', index=False)
        
    return output.getvalue()

def generate_pdf_report():
    """Generate a simple PDF report"""
    products = db.get_products()
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, "Rapport de Stock", ln=True, align='C')
    pdf.ln(10)
    
    # Table Header
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(10, 10, "ID", 1)
    pdf.cell(70, 10, "Produit", 1)
    pdf.cell(40, 10, "Categorie", 1)
    pdf.cell(30, 10, "Prix", 1)
    pdf.cell(30, 10, "Qte", 1)
    pdf.ln()
    
    # Table Content
    pdf.set_font("Arial", '', 10)
    for index, row in products.iterrows():
        pdf.cell(10, 10, str(row['id']), 1)
        pdf.cell(70, 10, str(row['name'])[:30], 1) # Truncate long names
        pdf.cell(40, 10, str(row['category']), 1)
        pdf.cell(30, 10, f"${row['price']}", 1)
        pdf.cell(30, 10, str(row['quantity']), 1)
        pdf.ln()
        
    # Summary
    pdf.ln(10)
    pdf.set_font("Arial", 'B', 12)
    total_value = (products['quantity'] * products['price']).sum()
    pdf.cell(200, 10, f"Valeur Totale du Stock: ${total_value:,.2f}", ln=True)
    
    # Output to simple file path logic for Streamlit download
    # In Streamlit, we usually return bytes, but FPDF 'output' returns a string in some versions or writes to file.
    # We will write to a temp file and return its content.
    
    # Correct way to return bytes in newer fpdf or generally safe way:
    # return pdf.output(dest='S').encode('latin-1') # Older versions
    
    # Let's use a tempfile to be safe across versions/platforms
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        pdf.output(tmp.name)
        return tmp.name
