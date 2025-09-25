"""Data models for the telecom test case generator."""

from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class TestCategory(str, Enum):
    """Test case categories based on 3GPP standards."""
    RF_CONFORMANCE = "RF Conformance"
    RRM_TESTS = "RRM Tests"
    PROTOCOL_TESTS = "Protocol Tests"
    SIM_USIM = "SIM/USIM Functionality"
    SECURITY = "Security Tests"
    INTEROPERABILITY = "Interoperability Tests"


class TestSubCategory(str, Enum):
    """Test case sub-categories."""
    # RF Conformance
    TRANSMIT_POWER = "Transmit Power"
    SPECTRUM_EMISSION = "Spectrum Emission"
    RECEIVER_SENSITIVITY = "Receiver Sensitivity"
    ADJACENT_CHANNEL = "Adjacent Channel"
    
    # RRM Tests
    HANDOVER = "Handover"
    POWER_CONTROL = "Power Control"
    ADMISSION_CONTROL = "Admission Control"
    LOAD_BALANCING = "Load Balancing"
    
    # Protocol Tests
    ATTACH_DETACH = "Attach/Detach"
    PAGING = "Paging"
    AUTHENTICATION = "Authentication"
    MOBILITY = "Mobility"
    
    # SIM/USIM
    CARD_DETECTION = "Card Detection"
    PIN_VERIFICATION = "PIN Verification"
    FILE_ACCESS = "File Access"
    SECURITY_FEATURES = "Security Features"


class TestCase(BaseModel):
    """Individual test case model."""
    serial_number: str = Field(..., description="Unique test case identifier")
    category: TestCategory = Field(..., description="Primary test category")
    sub_category: TestSubCategory = Field(..., description="Test sub-category")
    test_description: str = Field(..., description="Detailed test description")
    acceptance_criteria: str = Field(..., description="Test acceptance criteria")
    source_references: List[str] = Field(..., description="3GPP clause references")
    equipment_parameters: Dict[str, Any] = Field(default_factory=dict, description="Equipment-specific parameters")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None


class EquipmentSpecification(BaseModel):
    """Equipment specification model."""
    document_id: str = Field(..., description="Unique document identifier")
    filename: str = Field(..., description="Original filename")
    content: str = Field(..., description="Extracted text content")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Key equipment parameters")
    upload_timestamp: datetime = Field(default_factory=datetime.utcnow)
    file_type: str = Field(..., description="Document type (PDF, DOCX, etc.)")


class WebSearchSource(BaseModel):
    """Web search source information."""
    title: str = Field(..., description="Source title")
    url: str = Field(..., description="Source URL")
    snippet: str = Field(..., description="Content snippet")
    source_type: str = Field(..., description="Type of source (3gpp, vendor, industry)")
    search_term: str = Field(..., description="Search term that found this source")
    relevance_score: float = Field(..., description="Relevance score")
    relevance_rank: int = Field(..., description="Relevance ranking")


class GenerationRequest(BaseModel):
    """Test case generation request model."""
    equipment_spec: EquipmentSpecification = Field(..., description="Equipment specification")
    user_prompt: str = Field(..., description="User's test case requirements")
    categories: List[TestCategory] = Field(default_factory=list, description="Requested test categories")
    sub_categories: List[TestSubCategory] = Field(default_factory=list, description="Requested sub-categories")
    max_test_cases: int = Field(default=50, description="Maximum number of test cases to generate")


class GenerationResponse(BaseModel):
    """Test case generation response model."""
    request_id: str = Field(..., description="Unique request identifier")
    test_cases: List[TestCase] = Field(..., description="Generated test cases")
    generation_metadata: Dict[str, Any] = Field(default_factory=dict, description="Generation process metadata")
    web_sources: List[WebSearchSource] = Field(default_factory=list, description="Web search sources used")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = Field(default="completed", description="Generation status")


class UserFeedback(BaseModel):
    """User feedback on generated test cases."""
    test_case_id: str = Field(..., description="Test case identifier")
    rating: int = Field(..., ge=1, le=5, description="Rating from 1-5")
    comments: Optional[str] = Field(None, description="User comments")
    corrections: Optional[Dict[str, Any]] = Field(None, description="Suggested corrections")
    feedback_timestamp: datetime = Field(default_factory=datetime.utcnow)


class DocumentChunk(BaseModel):
    """Document chunk for vector storage."""
    chunk_id: str = Field(..., description="Unique chunk identifier")
    document_id: str = Field(..., description="Source document identifier")
    content: str = Field(..., description="Chunk text content")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Chunk metadata")
    embedding: Optional[List[float]] = Field(None, description="Vector embedding")
    source_reference: str = Field(..., description="Source document reference")


class SearchResult(BaseModel):
    """Search result from vector database."""
    chunk: DocumentChunk = Field(..., description="Matching document chunk")
    similarity_score: float = Field(..., description="Similarity score")
