from django.contrib import admin
from .models import ExtractionSession, Document, VerificationError

@admin.register(ExtractionSession)
class ExtractionSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'session_name', 'total_documents', 'successful_extractions', 'created_at')
    search_fields = ('session_name',)
    ordering = ('-created_at',)
    readonly_fields = ('total_documents', 'successful_extractions', 'created_at', 'updated_at')

@admin.register(Document) 
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('id', 'original_filename', 'document_type', 'extraction_status', 
                   'character_count', 'word_count', 'file_size_mb', 'created_at')
    search_fields = ('original_filename', 'extracted_text', 'session__session_name')
    list_filter = ('extraction_status', 'document_type', 'session')
    ordering = ('-created_at',)
    readonly_fields = ('file_size_mb', 'character_count', 'word_count', 'processing_time', 
                      'created_at', 'updated_at')
    
    fieldsets = (
        ('File Information', {
            'fields': ('session', 'original_filename', 'document_type', 'file_extension', 
                      'uploaded_file', 'file_size', 'file_size_mb')
        }),
        ('Extraction Results', {
            'fields': ('extraction_status', 'extracted_text', 'processing_time', 
                      'character_count', 'word_count', 'page_count')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(VerificationError)
class VerificationErrorAdmin(admin.ModelAdmin):
    list_display = ('id', 'document', 'error_message_preview', 'error_type', 'notified_admin', 'created_at')
    search_fields = ('document__original_filename', 'error_message', 'error_type')
    list_filter = ('error_type', 'notified_admin', 'created_at')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
    
    def error_message_preview(self, obj):
        return obj.error_message[:100] + '...' if len(obj.error_message) > 100 else obj.error_message
    error_message_preview.short_description = 'Error Message'