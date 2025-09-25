# Telecom Test Case Generator - System Flow Diagram

```mermaid
graph TB
    %% User Interface Layer
    subgraph "User Interface"
        UI[Web Interface<br/>Document Upload & Prompt Input]
        API[REST API<br/>FastAPI Endpoints]
    end

    %% Document Processing Layer
    subgraph "Document Processing"
        UP[Upload Handler<br/>File Validation]
        DP[Document Processor<br/>PDF/DOCX/Excel/TXT]
        EP[Parameter Extraction<br/>Equipment Specs]
    end

    %% Data Ingestion Layer
    subgraph "Data Ingestion"
        GD[3GPP Downloader<br/>Release 17/18 Specs]
        VC[Vector Chunking<br/>Text Segmentation]
        EM[Embedding Generation<br/>Sentence Transformers]
    end

    %% Vector Storage Layer
    subgraph "Vector Database"
        VS[FAISS Vector Store<br/>Semantic Search]
        VD[(Vector Database<br/>Document Embeddings)]
    end

    %% Agent Orchestration Layer
    subgraph "Agent System"
        TA[Test Case Agent<br/>Main Orchestrator]
        VR[Vector Retrieval<br/>3GPP Context Search]
        WS[Web Search Agent<br/>Additional Context]
        LC[LangChain Integration<br/>Workflow Management]
    end

    %% LLM Integration Layer
    subgraph "LLM Providers"
        OAI[OpenAI GPT-4<br/>Primary Provider]
        GEM[Google Gemini<br/>Fallback Provider]
        LM[LLM Manager<br/>Provider Selection]
    end

    %% Generation & Output Layer
    subgraph "Test Case Generation"
        PG[Prompt Generation<br/>Structured Templates]
        TC[Test Case Creation<br/>JSON Parsing]
        VAL[Validation<br/>Quality Checks]
    end

    %% Output & Evaluation Layer
    subgraph "Output & Evaluation"
        EXP[Export Engine<br/>CSV/Excel Generation]
        EVAL[Evaluation Metrics<br/>Quality Assessment]
        FB[Feedback System<br/>User Ratings]
    end

    %% Data Flow Connections
    UI --> UP
    API --> UP
    UP --> DP
    DP --> EP
    
    GD --> VC
    VC --> EM
    EM --> VD
    VD --> VS
    
    EP --> TA
    TA --> VR
    VR --> VS
    TA --> WS
    TA --> LC
    
    LC --> LM
    LM --> OAI
    LM --> GEM
    
    OAI --> PG
    GEM --> PG
    PG --> TC
    TC --> VAL
    
    VAL --> EXP
    VAL --> EVAL
    EXP --> UI
    FB --> EVAL

    %% Styling
    classDef userLayer fill:#e1f5fe
    classDef processLayer fill:#f3e5f5
    classDef dataLayer fill:#e8f5e8
    classDef agentLayer fill:#fff3e0
    classDef llmLayer fill:#fce4ec
    classDef outputLayer fill:#f1f8e9

    class UI,API userLayer
    class UP,DP,EP,GD,VC,EM processLayer
    class VS,VD dataLayer
    class TA,VR,WS,LC agentLayer
    class OAI,GEM,LM,PG,TC,VAL llmLayer
    class EXP,EVAL,FB outputLayer
```

## Detailed Component Flow

```mermaid
sequenceDiagram
    participant U as User
    participant UI as Web Interface
    participant API as FastAPI
    participant DP as Document Processor
    participant VS as Vector Store
    participant TA as Test Case Agent
    participant WS as Web Search
    participant LLM as LLM Provider
    participant EXP as Export Engine

    U->>UI: Upload Equipment Spec
    UI->>API: POST /upload-specification
    API->>DP: Process Document
    DP->>DP: Extract Text & Parameters
    DP-->>API: Return Document ID
    API-->>UI: Document Processed

    U->>UI: Enter Test Requirements
    UI->>API: POST /generate-test-cases
    API->>TA: Generate Test Cases

    TA->>VS: Search 3GPP Context
    VS-->>TA: Relevant Clauses

    TA->>WS: Search Additional Context
    WS-->>TA: Web Results

    TA->>LLM: Generate Test Cases
    LLM-->>TA: Structured Test Cases

    TA->>TA: Validate & Format
    TA-->>API: Test Cases Generated
    API-->>UI: Display Results

    U->>UI: Download Results
    UI->>API: GET /download
    API->>EXP: Generate CSV/Excel
    EXP-->>API: File Ready
    API-->>UI: Download File
```

## Data Architecture Flow

```mermaid
graph LR
    subgraph "Input Sources"
        SPEC[Equipment Specifications<br/>PDF/DOCX/Excel]
        GPP[3GPP Documents<br/>Release 17/18]
        WEB[Web Search Results<br/>Additional Context]
    end

    subgraph "Processing Pipeline"
        EXTRACT[Text Extraction<br/>Document Processing]
        CHUNK[Text Chunking<br/>Semantic Segmentation]
        EMBED[Embedding Generation<br/>Vector Creation]
        STORE[Vector Storage<br/>FAISS Index]
    end

    subgraph "Retrieval & Generation"
        SEARCH[Semantic Search<br/>Context Retrieval]
        AGENT[Agent Orchestration<br/>Workflow Management]
        GENERATE[LLM Generation<br/>Test Case Creation]
    end

    subgraph "Output & Quality"
        FORMAT[Structured Output<br/>JSON/CSV/Excel]
        VALIDATE[Quality Validation<br/>Completeness Check]
        METRICS[Evaluation Metrics<br/>Performance Tracking]
    end

    SPEC --> EXTRACT
    GPP --> EXTRACT
    WEB --> AGENT
    
    EXTRACT --> CHUNK
    CHUNK --> EMBED
    EMBED --> STORE
    
    STORE --> SEARCH
    SEARCH --> AGENT
    AGENT --> GENERATE
    
    GENERATE --> FORMAT
    FORMAT --> VALIDATE
    VALIDATE --> METRICS

    %% Styling
    classDef input fill:#e3f2fd
    classDef process fill:#f1f8e9
    classDef retrieval fill:#fff3e0
    classDef output fill:#fce4ec

    class SPEC,GPP,WEB input
    class EXTRACT,CHUNK,EMBED,STORE process
    class SEARCH,AGENT,GENERATE retrieval
    class FORMAT,VALIDATE,METRICS output
```

## Test Case Generation Workflow

```mermaid
flowchart TD
    START([User Uploads Spec]) --> VALIDATE{Valid File?}
    VALIDATE -->|No| ERROR1[❌ File Error]
    VALIDATE -->|Yes| EXTRACT[Extract Text & Parameters]
    
    EXTRACT --> PROMPT[User Enters Requirements]
    PROMPT --> SEARCH[Search 3GPP Context]
    
    SEARCH --> WEB{Need Web Search?}
    WEB -->|Yes| WEBSEARCH[Search Web for Context]
    WEB -->|No| COMBINE[Combine Context]
    WEBSEARCH --> COMBINE
    
    COMBINE --> PROMPTGEN[Generate LLM Prompt]
    PROMPTGEN --> LLMCALL[Call LLM Provider]
    
    LLMCALL --> PARSE{Valid JSON?}
    PARSE -->|No| RETRY[Retry with Fallback]
    PARSE -->|Yes| VALIDATE_TC[Validate Test Cases]
    
    RETRY --> LLMCALL
    VALIDATE_TC --> COMPLETE{All Fields Present?}
    
    COMPLETE -->|No| FILTER[Filter Incomplete Cases]
    COMPLETE -->|Yes| EXPORT[Generate Output]
    FILTER --> EXPORT
    
    EXPORT --> DOWNLOAD[User Downloads Results]
    DOWNLOAD --> FEEDBACK[Collect User Feedback]
    FEEDBACK --> END([Process Complete])

    %% Error paths
    ERROR1 --> END

    %% Styling
    classDef startEnd fill:#4caf50,color:#fff
    classDef process fill:#2196f3,color:#fff
    classDef decision fill:#ff9800,color:#fff
    classDef error fill:#f44336,color:#fff
    classDef success fill:#8bc34a,color:#fff

    class START,END startEnd
    class EXTRACT,SEARCH,COMBINE,PROMPTGEN,LLMCALL,VALIDATE_TC,EXPORT process
    class VALIDATE,WEB,PARSE,COMPLETE decision
    class ERROR1,RETRY,FILTER error
    class DOWNLOAD,FEEDBACK success
```
