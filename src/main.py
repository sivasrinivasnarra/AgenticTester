"""Main FastAPI application for the telecom test case generator."""

import os
import uuid
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from loguru import logger

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from config import settings
from models import (
    TestCase, TestCategory, TestSubCategory, 
    GenerationRequest, GenerationResponse, EquipmentSpecification
)
from data_ingestion.document_processor import DocumentProcessor
from vector_store.faiss_store import FAISSVectorStore
from agents.test_case_agent import TestCaseGenerationAgent


# Initialize FastAPI app
app = FastAPI(
    title="Automated Test-Case Generator for Telecom Equipment",
    description="Generate 3GPP conformance test cases from equipment specifications",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
document_processor = DocumentProcessor()
vector_store = FAISSVectorStore()
test_case_agent = TestCaseGenerationAgent(vector_store)

# In-memory storage for demo (replace with database in production)
generated_responses = {}
user_feedback = {}

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    logger.info("Starting Telecom Test Case Generator")
    
    # Check if vector store has data
    stats = vector_store.get_stats()
    if stats["total_chunks"] == 0:
        logger.info("Vector store is empty. Please run data ingestion first.")
    
    logger.info(f"Application started with {stats['total_chunks']} document chunks")


@app.get("/")
async def root():
    """Root endpoint - serve the web interface."""
    return FileResponse("static/index.html")

@app.get("/api")
async def api_info():
    """API information endpoint."""
    return {
        "message": "Automated Test-Case Generator for Telecom Equipment",
        "version": "1.0.0",
        "status": "running",
        "vector_store_stats": vector_store.get_stats()
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "vector_store_chunks": vector_store.get_stats()["total_chunks"]}


@app.post("/upload-specification")
async def upload_specification(file: UploadFile = File(...)):
    """Upload and process equipment specification document."""
    try:
        # Validate file type
        allowed_types = {'.pdf', '.docx', '.doc', '.xlsx', '.xls', '.txt'}
        file_ext = Path(file.filename).suffix.lower()
        
        if file_ext not in allowed_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type. Allowed types: {', '.join(allowed_types)}"
            )
        
        # Save uploaded file temporarily
        temp_path = Path(f"./temp/{uuid.uuid4()}{file_ext}")
        temp_path.parent.mkdir(exist_ok=True)
        
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process document
        try:
            chunks = document_processor.process_document(temp_path)
            
            if not chunks:
                raise HTTPException(status_code=400, detail="Failed to extract text from document. Please ensure the file is not corrupted and contains readable text.")
        except Exception as e:
            logger.error(f"Error processing document {file.filename}: {e}")
            raise HTTPException(status_code=400, detail=f"Error processing document: {str(e)}")
        
        # Create equipment specification
        spec = EquipmentSpecification(
            document_id=str(uuid.uuid4()),
            filename=file.filename,
            content=chunks[0].content,  # Use first chunk as main content
            file_type=file_ext,
            parameters=chunks[0].metadata  # Extract parameters from metadata
        )
        
        # Clean up temp file
        temp_path.unlink()
        
        logger.info(f"Processed specification: {file.filename}")
        return {
            "document_id": spec.document_id,
            "filename": spec.filename,
            "content_length": len(spec.content),
            "parameters": spec.parameters
        }
        
    except Exception as e:
        logger.error(f"Error processing specification: {e}")
        raise HTTPException(status_code=500, detail=str(e))


from pydantic import BaseModel

class TestCaseRequest(BaseModel):
    document_id: str
    user_prompt: str
    categories: Optional[List[str]] = None
    sub_categories: Optional[List[str]] = None
    max_test_cases: int = 50

@app.post("/generate-test-cases")
async def generate_test_cases(request: TestCaseRequest):
    """Generate test cases based on uploaded specification and user prompt."""
    try:
        # Create equipment specification (in production, retrieve from database)
        # For demo, we'll create a mock specification
        spec = EquipmentSpecification(
            document_id=request.document_id,
            filename="uploaded_spec.txt",
            content="Sample equipment specification content",
            file_type=".txt",
            parameters={"frequency_band": "n78", "power_class": "3"}
        )
        
        # Convert string categories to enum categories
        category_enums = []
        if request.categories:
            for cat in request.categories:
                try:
                    category_enums.append(TestCategory(cat))
                except ValueError:
                    logger.warning(f"Invalid category: {cat}")
        
        sub_category_enums = []
        if request.sub_categories:
            for sub_cat in request.sub_categories:
                try:
                    sub_category_enums.append(TestSubCategory(sub_cat))
                except ValueError:
                    logger.warning(f"Invalid sub-category: {sub_cat}")
        
        # Create generation request
        generation_request = GenerationRequest(
            equipment_spec=spec,
            user_prompt=request.user_prompt,
            categories=category_enums,
            sub_categories=sub_category_enums,
            max_test_cases=request.max_test_cases
        )
        
        # Generate test cases
        response = test_case_agent.generate_test_cases(generation_request)
        
        # Store response for later retrieval
        generated_responses[response.request_id] = response
        
        logger.info(f"Generated {len(response.test_cases)} test cases")
        return response
        
    except Exception as e:
        logger.error(f"Error generating test cases: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/test-cases/{request_id}")
async def get_test_cases(request_id: str):
    """Retrieve generated test cases by request ID."""
    if request_id not in generated_responses:
        raise HTTPException(status_code=404, detail="Request not found")
    
    return generated_responses[request_id]


@app.get("/test-cases/{request_id}/download")
async def download_test_cases(request_id: str, format: str = "csv"):
    """Download test cases in specified format."""
    if request_id not in generated_responses:
        raise HTTPException(status_code=404, detail="Request not found")
    
    response = generated_responses[request_id]
    
    try:
        if format.lower() == "csv":
            # Convert to CSV
            data = []
            for case in response.test_cases:
                data.append({
                    "Serial Number": case.serial_number,
                    "Category": case.category.value,
                    "Sub-Category": case.sub_category.value,
                    "Test Description": case.test_description,
                    "Acceptance Criteria": case.acceptance_criteria,
                    "Source References": "; ".join(case.source_references),
                    "Created At": case.created_at.isoformat()
                })
            
            df = pd.DataFrame(data)
            csv_path = f"./temp/{request_id}_test_cases.csv"
            df.to_csv(csv_path, index=False)
            
            return FileResponse(
                csv_path,
                media_type="text/csv",
                filename=f"test_cases_{request_id}.csv"
            )
        
        elif format.lower() == "excel":
            # Convert to Excel
            data = []
            for case in response.test_cases:
                data.append({
                    "Serial Number": case.serial_number,
                    "Category": case.category.value,
                    "Sub-Category": case.sub_category.value,
                    "Test Description": case.test_description,
                    "Acceptance Criteria": case.acceptance_criteria,
                    "Source References": "; ".join(case.source_references),
                    "Created At": case.created_at.isoformat()
                })
            
            df = pd.DataFrame(data)
            excel_path = f"./temp/{request_id}_test_cases.xlsx"
            df.to_excel(excel_path, index=False)
            
            return FileResponse(
                excel_path,
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                filename=f"test_cases_{request_id}.xlsx"
            )
        
        else:
            raise HTTPException(status_code=400, detail="Unsupported format. Use 'csv' or 'excel'")
            
    except Exception as e:
        logger.error(f"Error creating download file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/feedback/{request_id}")
async def submit_feedback(
    request_id: str,
    test_case_id: str,
    rating: int,
    comments: Optional[str] = None,
    corrections: Optional[dict] = None
):
    """Submit user feedback on generated test cases."""
    if request_id not in generated_responses:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if rating < 1 or rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    feedback = {
        "test_case_id": test_case_id,
        "rating": rating,
        "comments": comments,
        "corrections": corrections,
        "timestamp": "2024-01-01T00:00:00Z"  # In production, use actual timestamp
    }
    
    if request_id not in user_feedback:
        user_feedback[request_id] = []
    
    user_feedback[request_id].append(feedback)
    
    logger.info(f"Received feedback for test case {test_case_id}: rating {rating}")
    return {"message": "Feedback submitted successfully"}


@app.get("/categories")
async def get_test_categories():
    """Get available test categories and sub-categories."""
    return {
        "categories": [{"value": cat.value, "label": cat.value} for cat in TestCategory],
        "sub_categories": [{"value": sub.value, "label": sub.value} for sub in TestSubCategory]
    }


@app.get("/stats")
async def get_statistics():
    """Get system statistics."""
    return {
        "vector_store": vector_store.get_stats(),
        "generated_responses": len(generated_responses),
        "total_feedback": sum(len(feedback) for feedback in user_feedback.values())
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug
    )
