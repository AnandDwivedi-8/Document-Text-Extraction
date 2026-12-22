from django import forms


class DocumentUploadForm(forms.Form):
    """Form for uploading multiple files for text extraction."""
    session_name = forms.CharField(
        max_length=100, 
        required=False,
        initial="Document Extraction",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Session Name (optional)'})
    )
    # Note: We'll handle multiple files in the template with HTML5 multiple attribute
    # and process them in the view using request.FILES.getlist()

