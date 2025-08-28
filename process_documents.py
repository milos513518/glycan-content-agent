import os
import PyPDF2
from docx import Document
from pptx import Presentation
import json
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

class DocumentProcessor:
    def __init__(self):
        # Initialize embedding model
        print("Loading AI model for document processing...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize ChromaDB
        print("Setting up local database...")
        self.client = chromadb.PersistentClient(path="../database")
        self.collection = self.client.get_or_create_collection(
            name="glycan_documents",
            metadata={"hnsw:space": "cosine"}
        )
    
    def extract_pdf_text(self, pdf_path):
        """Extract text from PDF"""
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page_num, page in enumerate(reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text and page_text.strip():  # Only add non-empty pages
                            text += f"[Page {page_num + 1}] " + page_text + "\n\n"
                    except Exception as e:
                        print(f"Warning: Error reading page {page_num + 1}: {e}")
                        continue
                return text
        except Exception as e:
            print(f"Error processing PDF {pdf_path}: {e}")
            return ""
    
    def extract_docx_text(self, docx_path):
        """Extract text from Word document"""
        try:
            doc = Document(docx_path)
            text = ""
            for paragraph in doc.paragraphs:
                if paragraph.text and paragraph.text.strip():
                    text += paragraph.text + "\n"
            return text
        except Exception as e:
            print(f"Error processing DOCX {docx_path}: {e}")
            return ""
    
    def extract_pptx_text(self, pptx_path):
        """Extract text from PowerPoint"""
        try:
            prs = Presentation(pptx_path)
            text = ""
            for slide_num, slide in enumerate(prs.slides):
                slide_text = f"[Slide {slide_num + 1}] "
                for shape in slide.shapes:
                    try:
                        if hasattr(shape, "text") and shape.text and shape.text.strip():
                            slide_text += shape.text + " "
                    except Exception as e:
                        continue
                if slide_text != f"[Slide {slide_num + 1}] ":
                    text += slide_text + "\n\n"
            return text
        except Exception as e:
            print(f"Error processing PPTX {pptx_path}: {e}")
            return ""
    
    def chunk_text(self, text, chunk_size=1000, overlap=200):
        """Split text into overlapping chunks with improved error handling"""
        if not text or len(text) <= chunk_size:
            return [text] if text and text.strip() else []
            
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # Get the chunk
            chunk = text[start:end]
            
            # Try to break at sentence boundary if not at the end of text
            if end < len(text) and len(chunk) > chunk_size * 0.5:
                # Look for sentence endings
                sentence_ends = []
                for punct in ['.', '!', '?']:
                    pos = chunk.rfind(punct)
                    if pos > chunk_size * 0.5:  # Only consider breaks in the latter half
                        sentence_ends.append(pos)
                
                if sentence_ends:  # If we found valid sentence endings
                    best_end = max(sentence_ends)
                    end = start + best_end + 1
                    chunk = text[start:end]
                else:
                    # If no sentence endings, try to break at whitespace
                    space_pos = chunk.rfind(' ')
                    if space_pos > chunk_size * 0.7:  # Break at word boundary
                        end = start + space_pos
                        chunk = text[start:end]
            
            # Only add non-empty chunks
            if chunk and chunk.strip():
                chunks.append(chunk.strip())
            
            # Move to next chunk position
            start = end - overlap if end < len(text) else len(text)
            
            # Safety check to prevent infinite loops
            if start >= len(text) or (end >= len(text) and not overlap):
                break
        
        return chunks
    
    def process_all_documents(self, docs_folder="../documents"):
        """Process all documents in the folder"""
        print("Starting document processing...")
        print(f"Looking in folder: {docs_folder}")
        
        if not os.path.exists(docs_folder):
            print(f"Documents folder not found: {docs_folder}")
            print("Please create the 'documents' folder and add your PDF/Word/PowerPoint files")
            return
        
        files = os.listdir(docs_folder)
        pdf_files = [f for f in files if f.lower().endswith(('.pdf', '.docx', '.pptx', '.txt'))]
        
        if not pdf_files:
            print(f"No supported documents found in {docs_folder}")
            print("Supported formats: .pdf, .docx, .pptx, .txt")
            return
        
        print(f"Found {len(pdf_files)} documents to process")
        
        processed_count = 0
        total_chunks = 0
        failed_files = []
        
        # Create processed folder if it doesn't exist
        os.makedirs("../processed", exist_ok=True)
        
        for filename in pdf_files:
            filepath = os.path.join(docs_folder, filename)
            print(f"\nProcessing: {filename}")
            
            try:
                # Extract text based on file type
                text = ""
                if filename.lower().endswith('.pdf'):
                    text = self.extract_pdf_text(filepath)
                elif filename.lower().endswith('.docx'):
                    text = self.extract_docx_text(filepath)
                elif filename.lower().endswith('.pptx'):
                    text = self.extract_pptx_text(filepath)
                elif filename.lower().endswith('.txt'):
                    with open(filepath, 'r', encoding='utf-8') as f:
                        text = f.read()
                
                if not text or not text.strip():
                    print(f"Warning: No text extracted from {filename}")
                    continue
                
                print(f"Extracted {len(text)} characters")
                
                # Save raw text
                text_filename = f"../processed/{filename}.txt"
                with open(text_filename, 'w', encoding='utf-8') as f:
                    f.write(text)
                
                # Chunk the text
                chunks = self.chunk_text(text)
                print(f"Split into {len(chunks)} chunks")
                
                # Create embeddings and store in vector database
                valid_chunks = 0
                for i, chunk in enumerate(chunks):
                    if not chunk or len(chunk.strip()) < 50:  # Skip very short chunks
                        continue
                        
                    try:
                        # Generate embedding
                        embedding = self.model.encode(chunk).tolist()
                        
                        # Store in ChromaDB with unique ID
                        unique_id = f"{filename.replace('.', '_').replace(' ', '_')}_chunk_{i}"
                        
                        self.collection.add(
                            embeddings=[embedding],
                            documents=[chunk],
                            metadatas=[{
                                "filename": filename,
                                "chunk_id": i,
                                "total_chunks": len(chunks),
                                "char_count": len(chunk)
                            }],
                            ids=[unique_id]
                        )
                        valid_chunks += 1
                        
                    except Exception as e:
                        print(f"Warning: Error processing chunk {i}: {e}")
                        continue
                
                processed_count += 1
                total_chunks += valid_chunks
                print(f"Successfully processed {filename} -> {valid_chunks} chunks stored")
                
            except Exception as e:
                print(f"Error processing {filename}: {e}")
                failed_files.append(filename)
                continue
        
        print(f"\nProcessing Complete!")
        print(f"Documents processed: {processed_count}/{len(pdf_files)}")
        print(f"Total chunks in database: {total_chunks}")
        print(f"Database location: ../database/")
        print(f"Raw text saved to: ../processed/")
        
        if failed_files:
            print(f"\nFailed to process {len(failed_files)} files:")
            for file in failed_files:
                print(f"  - {file}")
        
        if processed_count > 0:
            print(f"\nYour knowledge base is ready!")
            print(f"Next step: Run 'python3 knowledge_search.py' to start the API server")

if __name__ == "__main__":
    print("Glycan Document Processor v1.0")
    print("=" * 50)
    
    processor = DocumentProcessor()
    processor.process_all_documents()
    
    print("\n" + "=" * 50)
    print("Processing finished!")