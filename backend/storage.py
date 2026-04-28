"""
BiasLens Storage Module
Handles local PDF storage and URL generation
"""

import os
from typing import Optional

class StorageClient:
    """
    Handles local storage for Bias Receipt PDFs.
    """
    
    def __init__(self):
        self.local_dir = "receipts"
        os.makedirs(self.local_dir, exist_ok=True)
        print(f"Local storage initialized in directory: {self.local_dir}")
    
    def save_pdf(self, pdf_bytes: bytes, filename: str) -> str:
        """
        Save PDF locally and return local file URL.
        """
        filepath = os.path.join(self.local_dir, filename)
        with open(filepath, "wb") as f:
            f.write(pdf_bytes)
        
        # Return localhost URL for the frontend
        # Note: The 'receipts' path must be mounted in FastAPI main.py
        return f"http://localhost:8000/receipts/{filename}"
