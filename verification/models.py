from django.db import models
from django.core.validators import FileExtensionValidator


class ExtractionSession(models.Model):
    """Represents a single upload/extraction session."""
    session_name = models.CharField(max_length=100, default="Extraction Session")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Session {self.id} - {self.session_name} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"
    
    @property
    def total_documents(self):
        return self.documents.count()
    
    @property
    def successful_extractions(self):
        return self.documents.filter(extraction_status='completed').count()


class Document(models.Model):
    """Represents an individual document/file that was processed."""
    EXTRACTION_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('processing', 'Processing'),
    ]
    
    DOCUMENT_TYPE_CHOICES = [
        ('image', 'Image'),
        ('pdf', 'PDF Document'),
        ('word', 'Word Document'),
        ('powerpoint', 'PowerPoint Presentation'),
        ('excel', 'Excel Spreadsheet'),
        ('text', 'Text File'),
        ('other', 'Other'),
    ]
    
    session = models.ForeignKey(ExtractionSession, on_delete=models.CASCADE, related_name='documents')
    original_filename = models.CharField(max_length=255, default='Unknown')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPE_CHOICES, default='other')
    file_extension = models.CharField(max_length=10, default='.unknown')
    file_size = models.IntegerField(default=0)  # Size in bytes
    
    # File storage - support both images and documents
    uploaded_file = models.FileField(
        upload_to='documents/',
        validators=[FileExtensionValidator(
            allowed_extensions=['pdf', 'docx', 'doc', 'pptx', 'ppt', 'xlsx', 'xls', 'txt',
                              'png', 'jpg', 'jpeg', 'tiff', 'tif', 'bmp', 'gif']
        )]
    )
    
    # Extraction results
    extracted_text = models.TextField(blank=True, null=True)
    extraction_status = models.CharField(max_length=20, choices=EXTRACTION_STATUS_CHOICES, default='pending')
    processing_time = models.FloatField(null=True, blank=True)  # Time in seconds
    
    # Metadata
    character_count = models.IntegerField(default=0)
    word_count = models.IntegerField(default=0)
    page_count = models.IntegerField(null=True, blank=True)  # For multi-page documents
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.original_filename} ({self.get_extraction_status_display()})"
    
    @property
    def file_size_mb(self):
        """Get file size in MB."""
        return round(self.file_size / (1024 * 1024), 2) if self.file_size else 0
    
    def determine_document_type(self):
        """Automatically determine document type from file extension."""
        ext = self.file_extension.lower()
        
        if ext in ['.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp', '.gif']:
            return 'image'
        elif ext == '.pdf':
            return 'pdf'
        elif ext in ['.docx', '.doc']:
            return 'word'
        elif ext in ['.pptx', '.ppt']:
            return 'powerpoint'
        elif ext in ['.xlsx', '.xls']:
            return 'excel'
        elif ext == '.txt':
            return 'text'
        else:
            return 'other'


class VerificationError(models.Model):
    """Stores errors that occurred during document processing."""
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='errors')
    error_message = models.TextField()
    error_type = models.CharField(max_length=50, default='processing_error')
    notified_admin = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Error in {self.document.original_filename}: {self.error_message[:50]}..."