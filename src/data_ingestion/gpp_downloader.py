"""3GPP document downloader and manager."""

import os
import requests
from pathlib import Path
from typing import List, Dict, Optional
from loguru import logger
import time

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from config import settings


class GPPDocumentDownloader:
    """Downloads and manages 3GPP specification documents."""
    
    def __init__(self, username: str = None, password: str = None):
        self.base_url = "https://www.3gpp.org/ftp/Specs/archive"
        self.docs_path = Path(settings.gpp_docs_path)
        self.docs_path.mkdir(parents=True, exist_ok=True)
        
        # Authentication credentials
        self.username = username or os.getenv('GPP_USERNAME')
        self.password = password or os.getenv('GPP_PASSWORD')
        
        # Session for authenticated requests
        self.session = requests.Session()
        if self.username and self.password:
            self.session.auth = (self.username, self.password)
        
        # Common 3GPP TS documents for telecom testing
        self.standard_documents = {
            # RAN (Radio Access Network) specifications
            "TS 38.101-1": "NR; User Equipment (UE) radio transmission and reception; Part 1: Range 1 Standalone",
            "TS 38.101-2": "NR; User Equipment (UE) radio transmission and reception; Part 2: Range 2 Standalone", 
            "TS 38.101-3": "NR; User Equipment (UE) radio transmission and reception; Part 3: Range 1 and Range 2 Interworking",
            "TS 38.104": "NR; Base Station (BS) radio transmission and reception",
            "TS 38.133": "NR; Requirements for support of radio resource management",
            "TS 38.141-1": "NR; Base Station (BS) conformance testing; Part 1: Conducted conformance testing",
            "TS 38.141-2": "NR; Base Station (BS) conformance testing; Part 2: Radiated conformance testing",
            "TS 38.521-1": "NR; User Equipment (UE) conformance specification; Radio transmission and reception; Part 1: Range 1 standalone",
            "TS 38.521-2": "NR; User Equipment (UE) conformance specification; Radio transmission and reception; Part 2: Range 2 standalone",
            "TS 38.521-3": "NR; User Equipment (UE) conformance specification; Radio transmission and reception; Part 3: Range 1 and Range 2 Interworking",
            
            # Core Network specifications
            "TS 24.501": "Non-Access-Stratum (NAS) protocol for 5G System (5GS)",
            "TS 24.502": "Access to the 3GPP 5G Core Network (5GCN) via non-3GPP access networks",
            "TS 29.500": "5G System; Technical Realization of Service Based Architecture (SBA)",
            "TS 29.501": "5G System; Principles and Guidelines for Services Definition",
            "TS 29.502": "5G System; Session Management Services; Stage 3",
            
            # Security specifications
            "TS 33.501": "Security architecture and procedures for 5G System",
            "TS 33.502": "Security aspects of 3GPP support for advanced 5G V2X services",
            
            # SIM/USIM specifications
            "TS 31.101": "UICC-terminal interface; Physical and logical characteristics",
            "TS 31.102": "Characteristics of the Universal Subscriber Identity Module (USIM) application",
            "TS 31.103": "Characteristics of the IP Multimedia Services Identity Module (ISIM) application",
        }
    
    def get_document_url(self, ts_number: str, release: str = "17") -> Optional[str]:
        """Construct download URL for a 3GPP TS document."""
        try:
            # Format: https://www.3gpp.org/ftp/Specs/archive/38_series/38.101-1/38101-1a00.zip
            series = ts_number.split('.')[0]
            doc_number = ts_number.replace('.', '').replace('-', '')
            
            # Common release versions
            release_suffix = {
                "15": "a00",  # Release 15
                "16": "b00",  # Release 16  
                "17": "c00",  # Release 17
                "18": "d00",  # Release 18
            }.get(release, "c00")
            
            filename = f"{doc_number}-{release_suffix}.zip"
            url = f"{self.base_url}/{series}_series/{ts_number}/{filename}"
            
            return url
        except Exception as e:
            logger.error(f"Error constructing URL for {ts_number}: {e}")
            return None
    
    def download_document(self, ts_number: str, release: str = "17") -> Optional[Path]:
        """Download a 3GPP TS document."""
        url = self.get_document_url(ts_number, release)
        if not url:
            return None
        
        try:
            logger.info(f"Downloading {ts_number} from {url}")
            
            # Create directory for this document
            doc_dir = self.docs_path / ts_number.replace('.', '_').replace('-', '_')
            doc_dir.mkdir(exist_ok=True)
            
            # Download file with authentication
            response = self.session.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            # Save file
            filename = url.split('/')[-1]
            file_path = doc_dir / filename
            
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.info(f"Downloaded {ts_number} to {file_path}")
            return file_path
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to download {ts_number}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error downloading {ts_number}: {e}")
            return None
    
    def download_standard_documents(self, release: str = "17", max_docs: int = 10) -> List[Path]:
        """Download a set of standard 3GPP documents."""
        downloaded_files = []
        
        for i, (ts_number, description) in enumerate(self.standard_documents.items()):
            if i >= max_docs:
                break
                
            logger.info(f"Downloading {ts_number}: {description}")
            file_path = self.download_document(ts_number, release)
            
            if file_path:
                downloaded_files.append(file_path)
            
            # Rate limiting
            time.sleep(1)
        
        return downloaded_files
    
    def extract_zip_file(self, zip_path: Path) -> List[Path]:
        """Extract ZIP file and return list of extracted files."""
        import zipfile
        
        try:
            extract_dir = zip_path.parent / "extracted"
            extract_dir.mkdir(exist_ok=True)
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            
            # Find PDF files in extracted directory
            pdf_files = list(extract_dir.rglob("*.pdf"))
            logger.info(f"Extracted {len(pdf_files)} PDF files from {zip_path}")
            
            return pdf_files
            
        except Exception as e:
            logger.error(f"Error extracting {zip_path}: {e}")
            return []
    
    def setup_initial_documents(self, release: str = "17") -> List[Path]:
        """Set up initial set of 3GPP documents for the system."""
        logger.info(f"Setting up initial 3GPP documents for Release {release}")
        
        # Download documents
        zip_files = self.download_standard_documents(release, max_docs=5)
        
        # Extract PDF files
        all_pdf_files = []
        for zip_file in zip_files:
            pdf_files = self.extract_zip_file(zip_file)
            all_pdf_files.extend(pdf_files)
        
        logger.info(f"Setup complete. Found {len(all_pdf_files)} PDF documents")
        return all_pdf_files
    
    def list_available_documents(self) -> List[Dict[str, str]]:
        """List available 3GPP documents with descriptions."""
        return [
            {"ts_number": ts, "description": desc}
            for ts, desc in self.standard_documents.items()
        ]
