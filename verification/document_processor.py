"""
Document Processing Utilities for Multi-Format Text Extraction

This module provides functionality to extract text from various document formats 
(PDF, Word, PowerPoint, Excel, etc.) for the document verification system.
"""

import os
import tempfile
from typing import List, Tuple, Optional, Dict
from pathlib import Path
import fitz  # PyMuPDF
from PIL import Image
import io
from docx import Document
import PyPDF2
from pptx import Presentation
from openpyxl import load_workbook
import pytesseract
import cv2
import numpy as np


class DocumentProcessor:
    def _extract_text_from_image_ocr(self, image_path: str) -> str:
        """Extract text from an image file using Tesseract OCR."""
        try:
            img = Image.open(image_path)
            # Optionally convert to grayscale for better OCR
            gray = img.convert('L')
            text = pytesseract.image_to_string(gray)
            return text.strip() if text.strip() else "No text found in image"
        except Exception as e:
            raise Exception(f"Failed to extract text from image: {e}")
    """
    Handles extraction of text from various document formats.
    Supports: PDF, DOCX, PPTX, XLSX, TXT, and image formats (PNG, JPG, TIFF, BMP).
    """
    
    SUPPORTED_FORMATS = {
        '.pdf': 'PDF Document',
        '.docx': 'Word Document', 
        '.doc': 'Word Document (Legacy)',
        '.pptx': 'PowerPoint Presentation',
        '.ppt': 'PowerPoint Presentation (Legacy)',
        '.xlsx': 'Excel Spreadsheet',
        '.xls': 'Excel Spreadsheet (Legacy)',
        '.txt': 'Text File',
        '.png': 'PNG Image',
        '.jpg': 'JPEG Image',
        '.jpeg': 'JPEG Image',
        '.tiff': 'TIFF Image',
        '.tif': 'TIFF Image',
        '.bmp': 'BMP Image',
        '.gif': 'GIF Image'
    }
    
    def __init__(self):
        """Initialize document processor."""
        pass
        
    def is_supported_format(self, file_path: str) -> bool:
        """
        Check if the file format is supported.
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if format is supported, False otherwise
        """
        file_ext = Path(file_path).suffix.lower()
        return file_ext in self.SUPPORTED_FORMATS
    
    def get_format_description(self, file_path: str) -> str:
        """Get human-readable format description."""
        file_ext = Path(file_path).suffix.lower()
        return self.SUPPORTED_FORMATS.get(file_ext, 'Unknown Format')
    
    def extract_text_from_file(self, file_path: str) -> str:
        """
        Extract text from various file formats.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Extracted text content as string
            
        Raises:
            ValueError: If file format is not supported
            Exception: If extraction fails
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.pdf':
            return self._extract_text_from_pdf(file_path)
        elif file_ext in ['.docx', '.doc']:
            return self._extract_text_from_docx(file_path)
        elif file_ext in ['.pptx', '.ppt']:
            return self._extract_text_from_pptx(file_path)
        elif file_ext in ['.xlsx', '.xls']:
            return self._extract_text_from_xlsx(file_path)
        elif file_ext == '.txt':
            return self._extract_text_from_txt(file_path)
        elif file_ext in ['.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp', '.gif']:
            return self._extract_text_from_image_ocr(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
    
    def _extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF using PyMuPDF, PyPDF2, and OCR fallback."""
        # Try PyMuPDF first
        try:
            doc = fitz.open(pdf_path)
            text_content = []
            for page_num in range(doc.page_count):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    text_content.append(f"=== Page {page_num + 1} ===\n{text}")
            doc.close()
            if text_content:
                return '\n\n'.join(text_content)
        except Exception:
            pass

        # Try PyPDF2 as a backup
        try:
            pdf_reader = PyPDF2.PdfReader(pdf_path)
            text_content = []
            for page_num, page in enumerate(pdf_reader.pages):
                text = page.extract_text()
                if text and text.strip():
                    text_content.append(f"=== Page {page_num + 1} ===\n{text}")
            if text_content:
                return '\n\n'.join(text_content)
        except Exception:
            pass

        # Fallback: OCR each page as image
        try:
            doc = fitz.open(pdf_path)
            ocr_text = []
            for page_num in range(doc.page_count):
                page = doc[page_num]
                pix = page.get_pixmap()
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                text = pytesseract.image_to_string(img)
                if text.strip():
                    ocr_text.append(f"=== OCR Page {page_num + 1} ===\n{text}")
            doc.close()
            if ocr_text:
                return '\n\n'.join(ocr_text)
        except Exception:
            pass

        return "No text found in PDF"
    
    def _format_tabular_text(self, text: str) -> str:
        """Try to detect and format tabular data in plain text."""
        lines = text.strip().split('\n')
        formatted_lines = []
        
        # Look for lines that seem like table rows (multiple columns separated by spaces)
        potential_table_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                if potential_table_lines and len(potential_table_lines) >= 3:  # Need at least 3 rows for a table
                    # End of potential table, format it
                    formatted_table = self._format_table_lines(potential_table_lines)
                    formatted_lines.append(formatted_table)
                    potential_table_lines = []
                elif potential_table_lines:
                    # Not enough lines for table, add as regular text
                    formatted_lines.extend(potential_table_lines)
                    potential_table_lines = []
                formatted_lines.append('')
                continue
            
            # Check if line looks like a table row
            if self._looks_like_table_row(line):
                potential_table_lines.append(line)
            else:
                # Not a table row
                if potential_table_lines and len(potential_table_lines) >= 3:
                    # Format the accumulated table
                    formatted_table = self._format_table_lines(potential_table_lines)
                    formatted_lines.append(formatted_table)
                elif potential_table_lines:
                    # Not enough for table, add as regular text
                    formatted_lines.extend(potential_table_lines)
                potential_table_lines = []
                formatted_lines.append(line)
        
        # Handle any remaining table at the end
        if potential_table_lines and len(potential_table_lines) >= 3:
            formatted_table = self._format_table_lines(potential_table_lines)
            formatted_lines.append(formatted_table)
        elif potential_table_lines:
            formatted_lines.extend(potential_table_lines)
        
        return '\n'.join(formatted_lines)
    
    def _looks_like_table_row(self, line: str) -> bool:
        """Check if a line looks like it could be a table row."""
        # Look for patterns that suggest tabular data
        parts = line.split()
        if len(parts) < 3:
            return False
        
        # Check for numeric patterns, consistent spacing, or specific characters
        has_numbers = any(part.isdigit() or any(c.isdigit() for c in part) for part in parts)
        has_consistent_parts = len(parts) >= 4
        
        # Also check for fixed-width column patterns (consistent character positions)
        has_consistent_spacing = self._has_consistent_spacing(line)
        
        return (has_numbers and has_consistent_parts) or has_consistent_spacing
    
    def _has_consistent_spacing(self, line: str) -> bool:
        """Check if line has consistent column spacing (fixed-width columns)."""
        # Look for patterns where data appears at consistent positions
        import re
        
        # Check if there are multiple "words" with consistent gaps between them
        words = []
        positions = []
        
        # Find all non-space sequences and their positions
        for match in re.finditer(r'\S+', line):
            words.append(match.group())
            positions.append(match.start())
        
        if len(words) < 3:
            return False
        
        # Check if positions follow a pattern (roughly equal spacing)
        if len(positions) >= 3:
            gaps = [positions[i+1] - positions[i] - len(words[i]) for i in range(len(positions)-1)]
            # If most gaps are similar (within reasonable variance), it's likely a table
            if gaps:
                avg_gap = sum(gaps) / len(gaps)
                consistent_gaps = sum(1 for gap in gaps if abs(gap - avg_gap) <= 3) / len(gaps)
                return consistent_gaps >= 0.6  # 60% of gaps are consistent
        
        return False
    
    def _format_table_lines(self, lines: list) -> str:
        """Format detected table lines as a Markdown table."""
        if not lines:
            return ""
        
        # Try to detect column positions by analyzing all lines
        column_positions = self._detect_column_positions(lines)
        
        if column_positions:
            # Use detected column positions to split lines
            rows = []
            for line in lines:
                cols = self._split_by_positions(line, column_positions)
                rows.append([col.strip() for col in cols])
        else:
            # Fallback to splitting by multiple spaces
            rows = []
            max_cols = 0
            
            for line in lines:
                # Split by multiple spaces (assumes columns are separated by multiple spaces)
                import re
                cols = re.split(r'\s{2,}', line.strip())
                rows.append(cols)
                max_cols = max(max_cols, len(cols))
            
            # Pad all rows to have the same number of columns
            for row in rows:
                while len(row) < max_cols:
                    row.append('')
        
        if not rows:
            return '\n'.join(lines)
        
        # Format as Markdown table
        header = '| ' + ' | '.join(rows[0]) + ' |'
        separator = '| ' + ' | '.join(['---'] * len(rows[0])) + ' |'
        body = '\n'.join(['| ' + ' | '.join(row) + ' |' for row in rows[1:]])
        
        return f"\n[Detected Table]\n{header}\n{separator}\n{body}\n"
    
    def _detect_column_positions(self, lines: list) -> list:
        """Detect column positions by analyzing character positions across lines."""
        if not lines:
            return []
        
        import re
        
        # Find all word positions across all lines
        all_positions = []
        for line in lines:
            positions = []
            for match in re.finditer(r'\S+', line):
                positions.append((match.start(), match.end()))
            all_positions.append(positions)
        
        if not all_positions:
            return []
        
        # Find common starting positions (column boundaries)
        start_positions = set()
        for positions in all_positions:
            for start, end in positions:
                start_positions.add(start)
        
        # Sort and filter positions to find likely column boundaries
        sorted_positions = sorted(start_positions)
        
        # Group nearby positions (within 2 characters) as the same column
        column_starts = []
        for pos in sorted_positions:
            if not column_starts or pos - column_starts[-1] > 2:
                column_starts.append(pos)
        
        return column_starts if len(column_starts) >= 2 else []
    
    def _split_by_positions(self, line: str, positions: list) -> list:
        """Split a line into columns based on detected positions."""
        if not positions:
            return [line]
        
        columns = []
        for i in range(len(positions)):
            start = positions[i]
            end = positions[i + 1] if i + 1 < len(positions) else len(line)
            column_text = line[start:end].strip()
            columns.append(column_text)
        
        return columns
    
    def _extract_text_from_docx(self, docx_path: str) -> str:
        """Extract text from Word document."""
        try:
            doc = Document(docx_path)
            paragraphs = []
            # Extract text from paragraphs
            for paragraph in doc.paragraphs:
                text = paragraph.text.strip()
                if text:
                    paragraphs.append(text)
            # Extract tables as Markdown
            for table in doc.tables:
                table_rows = []
                for row in table.rows:
                    row_cells = [cell.text.replace('\n', ' ').strip() for cell in row.cells]
                    table_rows.append(row_cells)
                if table_rows:
                    header = '| ' + ' | '.join(table_rows[0]) + ' |'
                    separator = '| ' + ' | '.join(['---'] * len(table_rows[0])) + ' |'
                    body = '\n'.join(['| ' + ' | '.join(r) + ' |' for r in table_rows[1:]])
                    table_md = f"\n[Table]\n{header}\n{separator}\n{body}\n"
                    paragraphs.append(table_md)
            # OCR from embedded images
            ocr_texts = []
            for rel in doc.part.rels.values():
                if rel.target_ref.endswith(('png', 'jpg', 'jpeg', 'bmp', 'gif', 'tiff')):
                    try:
                        img_bytes = rel.target_part.blob
                        img = Image.open(io.BytesIO(img_bytes))
                        ocr_text = pytesseract.image_to_string(img)
                        if ocr_text.strip():
                            ocr_texts.append(f"[OCR from embedded image]\n{ocr_text.strip()}")
                    except Exception:
                        pass
            all_text = '\n'.join(paragraphs)
            if ocr_texts:
                all_text += '\n\n' + '\n\n'.join(ocr_texts)
            return all_text if all_text.strip() else "No text found in document"
        except Exception as e:
            raise Exception(f"Failed to extract text from Word document: {e}")
    
    def _extract_text_from_pptx(self, pptx_path: str) -> str:
        """Extract text from PowerPoint presentation."""
        try:
            prs = Presentation(pptx_path)
            slides_text = []
            for slide_num, slide in enumerate(prs.slides, 1):
                slide_content = []
                slide_content.append(f"=== Slide {slide_num} ===")
                ocr_texts = []
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slide_content.append(shape.text.strip())
                    # OCR for images
                    if hasattr(shape, "image") or getattr(shape, "shape_type", None) == 13:  # 13 is PICTURE
                        try:
                            image = shape.image
                            img_bytes = image.blob
                            img = Image.open(io.BytesIO(img_bytes))
                            ocr_text = pytesseract.image_to_string(img)
                            if ocr_text.strip():
                                ocr_texts.append(f"[OCR from slide image]\n{ocr_text.strip()}")
                        except Exception:
                            pass
                if len(slide_content) > 1:
                    slide_block = '\n'.join(slide_content)
                    if ocr_texts:
                        slide_block += '\n\n' + '\n\n'.join(ocr_texts)
                    slides_text.append(slide_block)
            return '\n\n'.join(slides_text) if slides_text else "No text found in presentation"
        except Exception as e:
            raise Exception(f"Failed to extract text from PowerPoint: {e}")
    
    def _extract_text_from_xlsx(self, xlsx_path: str) -> str:
        """Extract text from Excel spreadsheet."""
        try:
            wb = load_workbook(xlsx_path, data_only=True)
            sheets_text = []
            
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                sheet_content = []
                sheet_content.append(f"=== Sheet: {sheet_name} ===")
                
                for row in ws.iter_rows(values_only=True):
                    row_text = []
                    for cell_value in row:
                        if cell_value is not None:
                            row_text.append(str(cell_value))
                    if row_text:
                        sheet_content.append(' | '.join(row_text))
                
                if len(sheet_content) > 1:  # More than just the sheet header
                    sheets_text.append('\n'.join(sheet_content))
            
            wb.close()
            return '\n\n'.join(sheets_text) if sheets_text else "No data found in spreadsheet"
            
        except Exception as e:
            raise Exception(f"Failed to extract text from Excel: {e}")
    
    def _extract_text_from_txt(self, txt_path: str) -> str:
        """Extract text from plain text file."""
        try:
            encodings = ['utf-8', 'utf-16', 'latin-1', 'cp1252']
            
            for encoding in encodings:
                try:
                    with open(txt_path, 'r', encoding=encoding) as file:
                        content = file.read()
                        return content if content.strip() else "File is empty"
                except UnicodeDecodeError:
                    continue
            
            raise Exception("Could not decode text file with any supported encoding")
            # Remove erroneous indentation
            gray = cv2.medianBlur(gray, 3)
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(gray, config='--oem 3 --psm 6')
            
            return text.strip() if text.strip() else "No text found in image"
            
        except Exception as e:
            raise Exception(f"Failed to perform OCR on image: {e}")
    
    def get_document_info(self, file_path: str) -> Dict:
        """
        Get information about a document file.
        
        Args:
            file_path: Path to the document
            
        Returns:
            Dictionary with document information
        """
        if not os.path.exists(file_path):
            return {'error': 'File not found'}
        
        path_obj = Path(file_path)
        file_ext = path_obj.suffix.lower()
        
        info = {
            'filename': path_obj.name,
            'extension': file_ext,
            'format_description': self.SUPPORTED_FORMATS.get(file_ext, 'Unknown'),
            'file_size': os.path.getsize(file_path),
            'is_supported': file_ext in self.SUPPORTED_FORMATS
        }
        
        # Add format-specific information
        try:
            if file_ext == '.pdf':
                doc = fitz.open(file_path)
                info['page_count'] = doc.page_count
                doc.close()
            elif file_ext in ['.docx']:
                doc = Document(file_path)
                info['paragraph_count'] = len(doc.paragraphs)
                info['table_count'] = len(doc.tables)
            elif file_ext == '.pptx':
                prs = Presentation(file_path)
                info['slide_count'] = len(prs.slides)
            elif file_ext == '.xlsx':
                wb = load_workbook(file_path, read_only=True)
                info['sheet_count'] = len(wb.sheetnames)
                info['sheet_names'] = wb.sheetnames
                wb.close()
            elif file_ext in ['.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp', '.gif']:
                with Image.open(file_path) as img:
                    info['image_size'] = img.size
                    info['image_mode'] = img.mode
        except Exception as e:
            info['format_info_error'] = str(e)
        
        return info
    
    @classmethod
    def get_supported_formats_list(cls) -> List[str]:
        """Get list of supported file extensions."""
        return list(cls.SUPPORTED_FORMATS.keys())
    
    @classmethod
    def get_supported_formats_string(cls) -> str:
        """Get comma-separated string of supported formats."""
        return ', '.join(cls.SUPPORTED_FORMATS.keys())