from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .forms import DocumentUploadForm
from .models import ExtractionSession, Document, VerificationError
from .document_processor import DocumentProcessor
import os
import time
from pathlib import Path


def index(request):
    """Main verification page with document upload form."""
    form = DocumentUploadForm()
    return render(request, 'verification/index.html', {'form': form})


def document_upload(request):
    """
    Handle multiple document uploads (via form) and extract text from each.
    """
    if request.method == 'POST':
        files = request.FILES.getlist('files')  # Get multiple files
        session_name = request.POST.get('session_name', 'Document Extraction')

        if not files:
            return render(request, 'verification/index.html', {
                'form': DocumentUploadForm(),
                'error': 'No files uploaded.'
            })

        # Create extraction session
        session = ExtractionSession.objects.create(session_name=session_name)
        
        # Initialize document processor
        processor = DocumentProcessor()
        
        extraction_results = []
        
        for uploaded_file in files:
            try:
                start_time = time.time()
                
                # Create document record
                file_ext = Path(uploaded_file.name).suffix.lower()
                doc = Document.objects.create(
                    session=session,
                    original_filename=uploaded_file.name,
                    file_extension=file_ext,
                    file_size=uploaded_file.size,
                    uploaded_file=uploaded_file,
                    extraction_status='processing'
                )
                
                # Determine document type
                doc.document_type = doc.determine_document_type()
                
                # Check if format is supported
                if not processor.is_supported_format(uploaded_file.name):
                    doc.extraction_status = 'failed'
                    doc.save()
                    VerificationError.objects.create(
                        document=doc,
                        error_message=f"Unsupported file format: {file_ext}",
                        error_type='unsupported_format'
                    )
                    continue
                
                # Extract text from the uploaded file
                file_path = doc.uploaded_file.path
                extracted_text = processor.extract_text_from_file(file_path)
                
                # Calculate processing time
                processing_time = time.time() - start_time
                
                # Update document with extraction results
                doc.extracted_text = extracted_text
                doc.character_count = len(extracted_text)
                doc.word_count = len(extracted_text.split()) if extracted_text else 0
                doc.processing_time = processing_time
                doc.extraction_status = 'completed'
                
                # Get additional document info
                doc_info = processor.get_document_info(file_path)
                if 'page_count' in doc_info:
                    doc.page_count = doc_info['page_count']
                
                doc.save()
                
                extraction_results.append({
                    'document': doc,
                    'success': True,
                    'text_preview': extracted_text[:200] + '...' if len(extracted_text) > 200 else extracted_text
                })

            except Exception as e:
                # Handle errors for individual files
                doc.extraction_status = 'failed'
                doc.save()
                
                VerificationError.objects.create(
                    document=doc,
                    error_message=f"Failed to process {uploaded_file.name}: {str(e)}",
                    error_type='processing_error'
                )
                
                extraction_results.append({
                    'document': doc,
                    'success': False,
                    'error': str(e)
                })

        return render(request, 'verification/result.html', {
            'session': session,
            'extraction_results': extraction_results
        })

    return redirect('index')





def extraction_result(request, session_id):
    """Display extraction results for a specific session."""
    session = get_object_or_404(ExtractionSession, id=session_id)
    documents = session.documents.all().order_by('-created_at')
    
    return render(request, 'verification/result.html', {
        'session': session,
        'documents': documents
    })


def document_detail(request, doc_id):
    """Display detailed view of a single document extraction."""
    document = get_object_or_404(Document, id=doc_id)
    errors = document.errors.all()
    
    return render(request, 'verification/document_detail.html', {
        'document': document,
        'errors': errors
    })


# For backwards compatibility - keeping the old function name
def verification_result(request, doc_id):
    """Redirect to document detail view."""
    return redirect('document_detail', doc_id=doc_id)