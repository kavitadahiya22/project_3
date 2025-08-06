"""
Pydantic models for penetration testing reports
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class SeverityLevel(str, Enum):
    """Vulnerability severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

class VulnerabilityType(str, Enum):
    """Types of vulnerabilities"""
    NETWORK = "network"
    WEB_APPLICATION = "web_application"
    SYSTEM = "system"
    DATABASE = "database"
    CONFIGURATION = "configuration"
    SOCIAL_ENGINEERING = "social_engineering"

class Vulnerability(BaseModel):
    """Individual vulnerability model"""
    id: str = Field(..., description="Unique vulnerability identifier")
    title: str = Field(..., description="Vulnerability title")
    description: str = Field(..., description="Detailed description")
    severity: SeverityLevel = Field(..., description="Vulnerability severity")
    type: VulnerabilityType = Field(..., description="Vulnerability type")
    cvss_score: Optional[float] = Field(default=None, description="CVSS score")
    cve_id: Optional[str] = Field(default=None, description="CVE identifier")
    affected_service: Optional[str] = Field(default=None, description="Affected service")
    port: Optional[int] = Field(default=None, description="Affected port")
    proof_of_concept: Optional[str] = Field(default=None, description="Proof of concept")
    remediation: str = Field(..., description="Remediation steps")
    references: Optional[List[str]] = Field(default=[], description="External references")

class ScanResult(BaseModel):
    """Scan result model"""
    scan_type: str = Field(..., description="Type of scan performed")
    target: str = Field(..., description="Target scanned")
    open_ports: List[int] = Field(default=[], description="Open ports found")
    services: Dict[int, str] = Field(default={}, description="Services by port")
    vulnerabilities: List[Vulnerability] = Field(default=[], description="Vulnerabilities found")
    scan_duration: float = Field(..., description="Scan duration in seconds")
    scan_timestamp: datetime = Field(..., description="When scan was performed")

class ReportSummary(BaseModel):
    """Report summary statistics"""
    total_vulnerabilities: int = Field(..., description="Total vulnerabilities found")
    critical_count: int = Field(default=0, description="Critical vulnerabilities")
    high_count: int = Field(default=0, description="High severity vulnerabilities")
    medium_count: int = Field(default=0, description="Medium severity vulnerabilities")
    low_count: int = Field(default=0, description="Low severity vulnerabilities")
    info_count: int = Field(default=0, description="Informational findings")
    risk_score: float = Field(..., description="Overall risk score (0-100)")

class ReportResponse(BaseModel):
    """Complete penetration test report"""
    report_id: str = Field(..., description="Unique report identifier")
    title: str = Field(..., description="Report title")
    target: str = Field(..., description="Target tested")
    scan_type: str = Field(..., description="Type of scan performed")
    generated_at: datetime = Field(..., description="Report generation timestamp")
    duration: float = Field(..., description="Total test duration in seconds")
    
    # Executive Summary
    executive_summary: str = Field(..., description="Executive summary")
    summary: ReportSummary = Field(..., description="Report statistics")
    
    # Technical Details
    scan_results: List[ScanResult] = Field(..., description="Detailed scan results")
    vulnerabilities: List[Vulnerability] = Field(..., description="All vulnerabilities found")
    
    # Recommendations
    recommendations: List[str] = Field(default=[], description="Security recommendations")
    next_steps: List[str] = Field(default=[], description="Recommended next steps")
    
    # Metadata
    methodology: str = Field(..., description="Testing methodology used")
    tools_used: List[str] = Field(default=[], description="Tools used in testing")
    tester_notes: Optional[str] = Field(default=None, description="Additional notes")

class ReportMetadata(BaseModel):
    """Report metadata for listing"""
    report_id: str = Field(..., description="Report identifier")
    title: str = Field(..., description="Report title")
    target: str = Field(..., description="Target tested")
    scan_type: str = Field(..., description="Scan type")
    generated_at: datetime = Field(..., description="Generation timestamp")
    vulnerability_count: int = Field(..., description="Total vulnerabilities")
    risk_score: float = Field(..., description="Risk score")
    status: str = Field(..., description="Report status")
