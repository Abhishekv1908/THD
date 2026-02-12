"""
Document Processor for PDF text and image extraction
Handles document chunking and preprocessing
"""

import fitz  # PyMuPDF
from PIL import Image
import io
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import logging
import hashlib
from datetime import datetime

from app.config import settings

logger = logging.getLogger(__name__)


class DocumentChunk:
    """Represents a chunk of document content"""
    
    def __init__(
        self,
        text: str,
        source: str,
        page_number: int,
        chunk_id: int,
        content_type: str = "text",
        image_path: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.text = text
        self.source = source
        self.page_number = page_number
        self.chunk_id = chunk_id
        self.content_type = content_type
        self.image_path = image_path
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert chunk to dictionary"""
        return {
            "text": self.text,
            "source": self.source,
            "page_number": self.page_number,
            "chunk_id": self.chunk_id,
            "content_type": self.content_type,
            "image_path": self.image_path,
            "metadata": self.metadata
        }


class DocumentProcessor:
    """Process PDF documents for multimodal RAG"""
    
    def __init__(self):
        """Initialize document processor"""
        self.chunk_size = settings.CHUNK_SIZE
        self.chunk_overlap = settings.CHUNK_OVERLAP
        self.max_image_size = settings.MAX_IMAGE_SIZE
        self.output_dir = Path(settings.DOCUMENT_PATH) / "extracted_images"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def process_pdf(self, pdf_path: str) -> Tuple[List[DocumentChunk], Dict[str, Any]]:
        """
        Process PDF and extract text and images
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Tuple of (chunks list, metadata dict)
        """
        try:
            pdf_path = Path(pdf_path)
            logger.info(f"Processing PDF: {pdf_path.name}")
            
            # Open PDF
            doc = fitz.open(pdf_path)
            chunks = []
            total_images = 0
            
            # Process each page
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Extract text
                text = page.get_text()
                if text.strip():
                    # Create text chunks
                    text_chunks = self._chunk_text(text, pdf_path.name, page_num + 1)
                    chunks.extend(text_chunks)
                
                # Extract images
                image_chunks = self._extract_images_from_page(
                    page, pdf_path.name, page_num + 1
                )
                chunks.extend(image_chunks)
                total_images += len(image_chunks)
            
            doc.close()
            
            # Generate metadata
            metadata = {
                "filename": pdf_path.name,
                "file_path": str(pdf_path),
                "total_pages": len(doc),
                "total_chunks": len(chunks),
                "total_images": total_images,
                "processed_date": datetime.utcnow().isoformat(),
                "file_size": pdf_path.stat().st_size,
                "checksum": self._compute_checksum(pdf_path)
            }
            
            logger.info(
                f"Processed {pdf_path.name}: "
                f"{len(chunks)} chunks, {total_images} images"
            )
            
            return chunks, metadata
            
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_path}: {e}")
            raise
    
    def _chunk_text(
        self, 
        text: str, 
        source: str, 
        page_number: int
    ) -> List[DocumentChunk]:
        """
        Split text into chunks with overlap
        
        Args:
            text: Text to chunk
            source: Source document name
            page_number: Page number
            
        Returns:
            List of text chunks
        """
        chunks = []
        words = text.split()
        
        if len(words) == 0:
            return chunks
        
        chunk_id = 0
        start = 0
        
        while start < len(words):
            # Get chunk
            end = start + self.chunk_size
            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words)
            
            # Create chunk object
            chunk = DocumentChunk(
                text=chunk_text,
                source=source,
                page_number=page_number,
                chunk_id=chunk_id,
                content_type="text",
                metadata={
                    "word_count": len(chunk_words),
                    "char_count": len(chunk_text)
                }
            )
            chunks.append(chunk)
            
            # Move to next chunk with overlap
            start = end - self.chunk_overlap
            chunk_id += 1
            
            # Break if we're at the end
            if end >= len(words):
                break
        
        return chunks
    
    def _extract_images_from_page(
        self, 
        page: fitz.Page, 
        source: str, 
        page_number: int
    ) -> List[DocumentChunk]:
        """
        Extract images from PDF page
        
        Args:
            page: PyMuPDF page object
            source: Source document name
            page_number: Page number
            
        Returns:
            List of image chunks
        """
        chunks = []
        image_list = page.get_images()
        
        for img_index, img in enumerate(image_list):
            try:
                # Get image data
                xref = img[0]
                base_image = page.parent.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]
                
                # Open image
                image = Image.open(io.BytesIO(image_bytes))
                
                # Resize if too large
                if max(image.size) > self.max_image_size:
                    image.thumbnail((self.max_image_size, self.max_image_size))
                
                # Save image
                image_filename = (
                    f"{Path(source).stem}_p{page_number}_img{img_index}.{image_ext}"
                )
                image_path = self.output_dir / image_filename
                image.save(image_path)
                
                # Create chunk with image reference
                chunk = DocumentChunk(
                    text=f"Image from page {page_number}",
                    source=source,
                    page_number=page_number,
                    chunk_id=img_index,
                    content_type="image",
                    image_path=str(image_path),
                    metadata={
                        "image_size": image.size,
                        "image_mode": image.mode,
                        "image_format": image_ext
                    }
                )
                chunks.append(chunk)
                
            except Exception as e:
                logger.warning(
                    f"Failed to extract image {img_index} from page {page_number}: {e}"
                )
                continue
        
        return chunks
    
    def _compute_checksum(self, file_path: Path) -> str:
        """Compute MD5 checksum of file"""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def process_directory(self, directory: str) -> List[Tuple[List[DocumentChunk], Dict[str, Any]]]:
        """
        Process all PDFs in a directory
        
        Args:
            directory: Directory path
            
        Returns:
            List of (chunks, metadata) tuples for each PDF
        """
        try:
            dir_path = Path(directory)
            pdf_files = list(dir_path.glob("*.pdf"))
            
            logger.info(f"Found {len(pdf_files)} PDF files in {directory}")
            
            results = []
            for pdf_file in pdf_files:
                try:
                    chunks, metadata = self.process_pdf(str(pdf_file))
                    results.append((chunks, metadata))
                except Exception as e:
                    logger.error(f"Failed to process {pdf_file.name}: {e}")
                    continue
            
            return results
            
        except Exception as e:
            logger.error(f"Error processing directory {directory}: {e}")
            raise
    
    def extract_text_from_chunk(self, chunk: DocumentChunk) -> str:
        """Extract clean text from chunk"""
        text = chunk.text.strip()
        # Remove excessive whitespace
        text = " ".join(text.split())
        return text
    
    def get_chunk_context(
        self, 
        chunk: DocumentChunk,
        window_size: int = 2
    ) -> str:
        """
        Get surrounding context for a chunk
        (This would need access to all chunks - simplified version)
        
        Args:
            chunk: Current chunk
            window_size: Number of chunks before/after to include
            
        Returns:
            Context string
        """
        # In a full implementation, this would fetch neighboring chunks
        # For now, return the chunk text with metadata
        context = f"Source: {chunk.source}, Page {chunk.page_number}\n"
        context += f"Content: {chunk.text}"
        return context


# Singleton instance
_document_processor = None

def get_document_processor() -> DocumentProcessor:
    """Get or create document processor singleton"""
    global _document_processor
    if _document_processor is None:
        _document_processor = DocumentProcessor()
    return _document_processor