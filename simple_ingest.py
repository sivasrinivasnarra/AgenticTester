#!/usr/bin/env python3
"""Simple 3GPP document ingestion without downloading."""

import sys
from pathlib import Path
from loguru import logger

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def create_sample_documents():
    """Create comprehensive sample 3GPP documents."""
    docs_path = Path("data/3gpp_docs")
    docs_path.mkdir(parents=True, exist_ok=True)
    
    # TS 38.101-1: UE Radio Transmission and Reception
    ts_38_101_1 = """3GPP TS 38.101-1 V17.0.0 (2022-03)
NR; User Equipment (UE) radio transmission and reception; Part 1: Range 1 Standalone

6.2 Transmit Power
6.2.1 Maximum Power Reduction (MPR)
The UE shall be capable of transmitting at the maximum power level specified in clause 6.2.1.1 with a tolerance of ±2 dB.

6.2.1.1 Maximum Output Power
For UE power class 3, the maximum output power shall be 23 dBm ±2 dB.
For UE power class 2, the maximum output power shall be 26 dBm ±2 dB.

6.2.2 Power Control
The UE shall implement power control according to the procedures specified in clause 6.2.2.1.

6.2.2.1 Power Control Accuracy
The power control accuracy shall be within ±0.5 dB of the commanded power level.

6.6 Spectrum Emission
6.6.1 Out-of-band emissions
The UE shall comply with the out-of-band emission limits specified in clause 6.6.1.1.

6.6.1.1 Out-of-band Emission Limits
Out-of-band emissions shall not exceed -13 dBm in any 1 MHz measurement bandwidth.

6.6.2 Adjacent Channel Leakage Ratio (ACLR)
The UE shall meet the ACLR requirements specified in clause 6.6.2.1.

6.6.2.1 ACLR Requirements
The ACLR shall be at least 30 dB for the first adjacent channel and 33 dB for the second adjacent channel.

7.3 Receiver Performance
7.3.1 Receiver Sensitivity
The UE receiver sensitivity shall be better than or equal to the minimum level specified in Table 7.3.1-1.

Table 7.3.1-1: Minimum Sensitivity Levels
Modulation    | Minimum Sensitivity (dBm)
QPSK          | -93
16QAM         | -89
64QAM         | -84
256QAM        | -79

7.3.2 Adjacent Channel Selectivity
The UE shall demonstrate adjacent channel selectivity as specified in clause 7.3.2.1.

7.3.2.1 ACS Requirements
The adjacent channel selectivity shall be at least 30 dB for the specified test conditions.

7.3.3 Blocking Characteristics
The UE shall meet the blocking requirements specified in clause 7.3.3.1.

7.3.3.1 Blocking Requirements
The UE shall maintain performance when subjected to blocking signals as specified in Table 7.3.3-1.

Table 7.3.3-1: Blocking Requirements
Frequency Offset | Blocking Level (dBm)
±5 MHz          | -56
±10 MHz         | -44
±15 MHz         | -30
"""
    
    # TS 38.104: Base Station Radio Transmission and Reception
    ts_38_104 = """3GPP TS 38.104 V17.0.0 (2022-03)
NR; Base Station (BS) radio transmission and reception

6.1 Transmit Power
6.1.1 Maximum Output Power
The BS shall be capable of transmitting at the maximum power level specified in clause 6.1.1.1.

6.1.1.1 Power Class Requirements
For power class 1 BS, the maximum output power shall be 38 dBm ±2 dB.
For power class 2 BS, the maximum output power shall be 32 dBm ±2 dB.
For power class 3 BS, the maximum output power shall be 26 dBm ±2 dB.

6.1.2 Power Control
The BS shall implement power control according to the procedures specified in clause 6.1.2.1.

6.1.2.1 Power Control Accuracy
The power control accuracy shall be within ±0.3 dB of the commanded power level.

6.6 Spectrum Emission
6.6.1 Out-of-band emissions
The BS shall comply with the out-of-band emission limits specified in clause 6.6.1.1.

6.6.1.1 Out-of-band Emission Limits
Out-of-band emissions shall not exceed -13 dBm in any 1 MHz measurement bandwidth.

6.6.2 Adjacent Channel Leakage Ratio (ACLR)
The BS shall meet the ACLR requirements specified in clause 6.6.2.1.

6.6.2.1 ACLR Requirements
The ACLR shall be at least 45 dB for the first adjacent channel and 50 dB for the second adjacent channel.

7.2 Receiver Performance
7.2.1 Receiver Sensitivity
The BS receiver sensitivity shall be better than or equal to the minimum level specified in Table 7.2.1-1.

Table 7.2.1-1: Minimum Sensitivity Levels
Modulation    | Minimum Sensitivity (dBm)
QPSK          | -95
16QAM         | -91
64QAM         | -86
256QAM        | -81

7.2.2 Adjacent Channel Selectivity
The BS shall demonstrate adjacent channel selectivity as specified in clause 7.2.2.1.

7.2.2.1 ACS Requirements
The adjacent channel selectivity shall be at least 35 dB for the specified test conditions.

7.2.3 Blocking Characteristics
The BS shall meet the blocking requirements specified in clause 7.2.3.1.

7.2.3.1 Blocking Requirements
The BS shall maintain performance when subjected to blocking signals as specified in Table 7.2.3-1.

Table 7.2.3-1: Blocking Requirements
Frequency Offset | Blocking Level (dBm)
±5 MHz          | -58
±10 MHz         | -46
±15 MHz         | -32
"""
    
    # TS 38.133: RRM Requirements
    ts_38_133 = """3GPP TS 38.133 V17.0.0 (2022-03)
NR; Requirements for support of radio resource management

6.1 Power Control
6.1.1 Uplink Power Control
The UE shall implement uplink power control according to the procedures specified in clause 6.1.1.1.

6.1.1.1 Power Control Procedures
The UE shall adjust its transmit power based on TPC commands received from the network.

6.1.1.2 Power Control Accuracy
The uplink power control accuracy shall be within ±0.5 dB of the commanded power level.

6.1.2 Downlink Power Control
The BS shall implement downlink power control according to the procedures specified in clause 6.1.2.1.

6.1.2.1 Power Control Accuracy
The downlink power control accuracy shall be within ±0.3 dB of the commanded power level.

7.2 Handover
7.2.1 Handover Procedures
The UE shall support handover procedures as specified in clause 7.2.1.1.

7.2.1.1 Handover Success Rate
The handover success rate shall be at least 95% under normal conditions.

7.2.2 Handover Timing
The handover procedure shall complete within 100 ms for intra-frequency handover.
The handover procedure shall complete within 200 ms for inter-frequency handover.

7.2.3 Handover Measurement Requirements
The UE shall perform handover measurements according to the requirements specified in clause 7.2.3.1.

7.2.3.1 Measurement Accuracy
The measurement accuracy shall be within ±2 dB for RSRP and ±1 dB for RSRQ.

7.3 Admission Control
7.3.1 Admission Control Procedures
The UE shall follow admission control procedures as specified in clause 7.3.1.1.

7.3.1.1 Admission Control Criteria
The UE shall be admitted to the network based on the criteria specified in clause 7.3.1.2.

7.3.1.2 Admission Control Parameters
The admission control shall consider the following parameters:
- Available resources
- UE capabilities
- Network load
- Quality of Service requirements

7.4 Load Balancing
7.4.1 Load Balancing Procedures
The UE shall participate in load balancing procedures as specified in clause 7.4.1.1.

7.4.1.1 Load Balancing Criteria
The load balancing shall be performed based on the criteria specified in clause 7.4.1.2.

7.4.1.2 Load Balancing Parameters
The load balancing shall consider the following parameters:
- Cell load
- UE distribution
- Traffic patterns
- Resource availability

7.5 Mobility Management
7.5.1 Mobility Procedures
The UE shall support mobility procedures as specified in clause 7.5.1.1.

7.5.1.1 Mobility Success Rate
The mobility success rate shall be at least 98% under normal conditions.

7.5.2 Mobility Timing
The mobility procedure shall complete within 150 ms for intra-RAT mobility.
"""
    
    # TS 38.141-1: BS Conformance Testing
    ts_38_141_1 = """3GPP TS 38.141-1 V17.0.0 (2022-03)
NR; Base Station (BS) conformance testing; Part 1: Conducted conformance testing

6.1 Transmit Power Tests
6.1.1 Maximum Output Power Test
The BS shall be tested for maximum output power according to the procedures specified in clause 6.1.1.1.

6.1.1.1 Test Procedure
The test shall be performed at the maximum power level for each supported frequency band.

6.1.1.2 Test Requirements
The measured power shall be within ±2 dB of the specified maximum power level.

6.1.2 Power Control Test
The BS shall be tested for power control accuracy according to the procedures specified in clause 6.1.2.1.

6.1.2.1 Test Procedure
The test shall be performed at various power levels within the operating range.

6.1.2.2 Test Requirements
The power control accuracy shall be within ±0.3 dB of the commanded power level.

6.2 Spectrum Emission Tests
6.2.1 Out-of-band Emission Test
The BS shall be tested for out-of-band emissions according to the procedures specified in clause 6.2.1.1.

6.2.1.1 Test Procedure
The test shall be performed at the maximum power level for each supported frequency band.

6.2.1.2 Test Requirements
Out-of-band emissions shall not exceed -13 dBm in any 1 MHz measurement bandwidth.

6.2.2 ACLR Test
The BS shall be tested for ACLR according to the procedures specified in clause 6.2.2.1.

6.2.2.1 Test Procedure
The test shall be performed with a modulated signal at the maximum power level.

6.2.2.2 Test Requirements
The ACLR shall be at least 45 dB for the first adjacent channel and 50 dB for the second adjacent channel.

7.1 Receiver Performance Tests
7.1.1 Receiver Sensitivity Test
The BS shall be tested for receiver sensitivity according to the procedures specified in clause 7.1.1.1.

7.1.1.1 Test Procedure
The test shall be performed with a modulated signal at the minimum sensitivity level.

7.1.1.2 Test Requirements
The receiver sensitivity shall meet the requirements specified in Table 7.1.1-1.

Table 7.1.1-1: Receiver Sensitivity Requirements
Modulation    | Minimum Sensitivity (dBm)
QPSK          | -95
16QAM         | -91
64QAM         | -86
256QAM        | -81

7.1.2 Adjacent Channel Selectivity Test
The BS shall be tested for adjacent channel selectivity according to the procedures specified in clause 7.1.2.1.

7.1.2.1 Test Procedure
The test shall be performed with a wanted signal and an adjacent channel interferer.

7.1.2.2 Test Requirements
The adjacent channel selectivity shall be at least 35 dB for the specified test conditions.
"""
    
    # Write documents to files
    documents = {
        "TS_38.101-1_v17.0.0.txt": ts_38_101_1,
        "TS_38.104_v17.0.0.txt": ts_38_104,
        "TS_38.133_v17.0.0.txt": ts_38_133,
        "TS_38.141-1_v17.0.0.txt": ts_38_141_1,
    }
    
    for filename, content in documents.items():
        file_path = docs_path / filename
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.info(f"Created sample document: {filename}")
    
    return list(docs_path.glob("*.txt"))

def main():
    """Main function to ingest sample 3GPP documents."""
    logger.info("Creating sample 3GPP documents...")
    
    try:
        # Create sample documents
        pdf_files = create_sample_documents()
        
        if not pdf_files:
            logger.error("No sample documents created")
            return 1
        
        logger.info(f"Created {len(pdf_files)} sample documents")
        
        # Import and initialize components
        from data_ingestion.document_processor import DocumentProcessor
        from vector_store.faiss_store import FAISSVectorStore
        
        processor = DocumentProcessor()
        vector_store = FAISSVectorStore()
        
        # Process documents
        logger.info("Processing documents...")
        total_chunks = 0
        for doc_file in pdf_files:
            try:
                logger.info(f"Processing: {doc_file.name}")
                chunks = processor.process_document(doc_file)
                
                if chunks:
                    chunk_ids = vector_store.add_chunks(chunks)
                    total_chunks += len(chunk_ids)
                    logger.info(f"  ✅ Added {len(chunk_ids)} chunks")
                else:
                    logger.warning(f"  ⚠️  No chunks created from {doc_file.name}")
                    
            except Exception as e:
                logger.error(f"  ❌ Error processing {doc_file.name}: {e}")
                continue
        
        # Print final statistics
        stats = vector_store.get_stats()
        logger.info(f"\n🎉 Ingestion complete!")
        logger.info(f"📊 Total chunks in vector store: {stats['total_chunks']}")
        logger.info(f"📈 Chunks added in this run: {total_chunks}")
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        return 1

if __name__ == "__main__":
    exit(main())
