#!/usr/bin/env python3
"""
Test script to debug PDF extraction issues
"""

import sys
import fitz  # PyMuPDF
import PyPDF2
from pathlib import Path

def test_pdf_extraction(pdf_path):
    print(f"Testing PDF extraction for: {pdf_path}")
    print("=" * 50)
    
    # Test 1: PyMuPDF
    print("\n1. Testing PyMuPDF (fitz):")
    try:
        doc = fitz.open(pdf_path)
        print(f"   Document has {doc.page_count} page(s)")
        
        for page_num in range(doc.page_count):
            page = doc[page_num]
            text = page.get_text()
            print(f"   Page {page_num + 1} text length: {len(text)} characters")
            print(f"   First 200 characters: {repr(text[:200])}")
            
            # Try different text extraction methods
            text_dict = page.get_text("dict")
            print(f"   Dict extraction blocks: {len(text_dict.get('blocks', []))}")
            
        doc.close()
    except Exception as e:
        print(f"   PyMuPDF failed: {e}")
    
    # Test 2: PyPDF2
    print("\n2. Testing PyPDF2:")
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            print(f"   Document has {len(pdf_reader.pages)} page(s)")
            
            for page_num, page in enumerate(pdf_reader.pages):
                text = page.extract_text()
                print(f"   Page {page_num + 1} text length: {len(text)} characters")
                print(f"   First 200 characters: {repr(text[:200])}")
    except Exception as e:
        print(f"   PyPDF2 failed: {e}")
    
    # Test 3: Check if it's an image-based PDF
    print("\n3. Checking if PDF contains images:")
    try:
        doc = fitz.open(pdf_path)
        for page_num in range(doc.page_count):
            page = doc[page_num]
            image_list = page.get_images()
            print(f"   Page {page_num + 1} has {len(image_list)} image(s)")
            
            if image_list:
                print("   This might be an image-based PDF requiring OCR")
        doc.close()
    except Exception as e:
        print(f"   Image check failed: {e}")

if __name__ == "__main__":
    pdf_path = "documents/ASCII_TABLE.pdf"
    if Path(pdf_path).exists():
        test_pdf_extraction(pdf_path)
    else:
        print(f"PDF file not found: {pdf_path}")
        print("Available files in documents/:")
        docs_dir = Path("documents")
        if docs_dir.exists():
            for file in docs_dir.iterdir():
                print(f"  {file.name}")