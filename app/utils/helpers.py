"""
Utility functions and helpers
"""

import logging
import uuid
import hashlib
import ipaddress
import os
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Union
import re

def setup_logging(log_level: str = "INFO"):
    """Setup application logging"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('pentest.log')
        ]
    )

def generate_report_id() -> str:
    """Generate unique report ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_suffix = str(uuid.uuid4())[:8]
    return f"PENTEST-{timestamp}-{random_suffix}"

def validate_target(target: str) -> bool:
    """Validate target IP address or hostname"""
    # Check if it's a valid IP address
    try:
        ipaddress.ip_address(target)
        return True
    except ValueError:
        pass
    
    # Check if it's a valid hostname/domain
    hostname_pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$'
    return bool(re.match(hostname_pattern, target))

def calculate_cvss_score(
    attack_vector: str = "N",
    attack_complexity: str = "L", 
    privileges_required: str = "N",
    user_interaction: str = "N",
    scope: str = "U",
    confidentiality: str = "H",
    integrity: str = "H",
    availability: str = "H"
) -> float:
    """Calculate CVSS v3.1 base score"""
    
    # Impact sub-score calculation
    impact_weights = {
        "confidentiality": {"N": 0, "L": 0.22, "H": 0.56},
        "integrity": {"N": 0, "L": 0.22, "H": 0.56},
        "availability": {"N": 0, "L": 0.22, "H": 0.56}
    }
    
    isc_base = 1 - (
        (1 - impact_weights["confidentiality"][confidentiality]) *
        (1 - impact_weights["integrity"][integrity]) *
        (1 - impact_weights["availability"][availability])
    )
    
    if scope == "U":
        impact = 6.42 * isc_base
    else:  # Changed scope
        impact = 7.52 * (isc_base - 0.029) - 3.25 * (isc_base - 0.02) ** 15
    
    # Exploitability sub-score calculation
    exploit_weights = {
        "attack_vector": {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.2},
        "attack_complexity": {"L": 0.77, "H": 0.44},
        "privileges_required": {
            "N": 0.85,
            "L": 0.62 if scope == "U" else 0.68,
            "H": 0.27 if scope == "U" else 0.5
        },
        "user_interaction": {"N": 0.85, "R": 0.62}
    }
    
    exploitability = (
        8.22 *
        exploit_weights["attack_vector"][attack_vector] *
        exploit_weights["attack_complexity"][attack_complexity] *
        exploit_weights["privileges_required"][privileges_required] *
        exploit_weights["user_interaction"][user_interaction]
    )
    
    # Calculate base score
    if impact <= 0:
        return 0.0
    elif scope == "U":
        base_score = min(impact + exploitability, 10)
    else:
        base_score = min(1.08 * (impact + exploitability), 10)
    
    return round(base_score, 1)

def classify_risk_level(cvss_score: float) -> str:
    """Classify risk level based on CVSS score"""
    if cvss_score >= 9.0:
        return "critical"
    elif cvss_score >= 7.0:
        return "high"
    elif cvss_score >= 4.0:
        return "medium"
    elif cvss_score >= 0.1:
        return "low"
    else:
        return "info"

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file operations"""
    # Remove or replace invalid characters
    invalid_chars = r'[<>:"/\\|?*]'
    sanitized = re.sub(invalid_chars, '_', filename)
    
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(' .')
    
    # Limit length
    max_length = 255
    if len(sanitized) > max_length:
        name, ext = os.path.splitext(sanitized)
        sanitized = name[:max_length - len(ext)] + ext
    
    return sanitized

def format_timestamp(timestamp: datetime = None) -> str:
    """Format timestamp for reports"""
    if timestamp is None:
        timestamp = datetime.now(timezone.utc)
    return timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")

def hash_target(target: str) -> str:
    """Create hash of target for anonymization"""
    return hashlib.sha256(target.encode()).hexdigest()[:16]

def parse_port_list(port_string: str) -> List[int]:
    """Parse port string into list of ports"""
    ports = []
    
    # Split by commas
    parts = port_string.split(',')
    
    for part in parts:
        part = part.strip()
        
        if '-' in part:
            # Port range
            try:
                start, end = map(int, part.split('-'))
                ports.extend(range(start, end + 1))
            except ValueError:
                continue
        else:
            # Single port
            try:
                ports.append(int(part))
            except ValueError:
                continue
    
    # Remove duplicates and sort
    return sorted(list(set(ports)))

def create_vulnerability_id(target: str, vuln_type: str, port: int = None) -> str:
    """Create unique vulnerability ID"""
    base_string = f"{target}-{vuln_type}"
    if port:
        base_string += f"-{port}"
    
    vuln_hash = hashlib.md5(base_string.encode()).hexdigest()[:8]
    return f"VULN-{vuln_hash.upper()}"

def get_service_info(port: int) -> Dict[str, str]:
    """Get service information for common ports"""
    services = {
        21: {"name": "FTP", "description": "File Transfer Protocol"},
        22: {"name": "SSH", "description": "Secure Shell"},
        23: {"name": "Telnet", "description": "Telnet Protocol"},
        25: {"name": "SMTP", "description": "Simple Mail Transfer Protocol"},
        53: {"name": "DNS", "description": "Domain Name System"},
        80: {"name": "HTTP", "description": "Hypertext Transfer Protocol"},
        110: {"name": "POP3", "description": "Post Office Protocol v3"},
        143: {"name": "IMAP", "description": "Internet Message Access Protocol"},
        443: {"name": "HTTPS", "description": "HTTP over SSL/TLS"},
        993: {"name": "IMAPS", "description": "IMAP over SSL"},
        995: {"name": "POP3S", "description": "POP3 over SSL"},
        1433: {"name": "MSSQL", "description": "Microsoft SQL Server"},
        3306: {"name": "MySQL", "description": "MySQL Database"},
        3389: {"name": "RDP", "description": "Remote Desktop Protocol"},
        5432: {"name": "PostgreSQL", "description": "PostgreSQL Database"},
        6379: {"name": "Redis", "description": "Redis Database"},
        27017: {"name": "MongoDB", "description": "MongoDB Database"}
    }
    
    return services.get(port, {"name": "Unknown", "description": "Unknown Service"})

def format_duration(seconds: float) -> str:
    """Format duration in human-readable format"""
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f} minutes"
    else:
        hours = seconds / 3600
        return f"{hours:.1f} hours"

class SecurityLogger:
    """Security-focused logger for audit trails"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(f"security.{name}")
    
    def log_scan_start(self, target: str, scan_type: str, user: str = "system"):
        """Log scan initiation"""
        self.logger.info(f"SCAN_START: {user} initiated {scan_type} scan on {target}")
    
    def log_scan_complete(self, target: str, duration: float, vulns_found: int):
        """Log scan completion"""
        self.logger.info(f"SCAN_COMPLETE: {target} scan completed in {format_duration(duration)}, {vulns_found} vulnerabilities found")
    
    def log_vulnerability_found(self, target: str, vuln_type: str, severity: str):
        """Log vulnerability discovery"""
        self.logger.warning(f"VULN_FOUND: {severity.upper()} {vuln_type} vulnerability in {target}")
    
    def log_report_generated(self, report_id: str, target: str):
        """Log report generation"""
        self.logger.info(f"REPORT_GENERATED: Report {report_id} generated for {target}")
    
    def log_error(self, operation: str, error: str, target: str = None):
        """Log errors"""
        target_info = f" for {target}" if target else ""
        self.logger.error(f"ERROR: {operation} failed{target_info}: {error}")

# Create global security logger
security_logger = SecurityLogger("pentest")
