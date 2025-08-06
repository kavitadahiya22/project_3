"""
Network Scanner Agent for port scanning and service detection
"""

from crewai import Task
from typing import List, Dict, Any
import socket
import subprocess
import json
import asyncio
from concurrent.futures import ThreadPoolExecutor
from langchain.tools import BaseTool
from langchain.agents import Tool

from app.agents.base_agent import BaseAgent

class PortScannerTool(BaseTool):
    """Tool for scanning ports on target systems"""
    
    name = "Port Scanner"
    description = "Scan ports on target systems to identify open services"
    
    def _run(self, target: str, ports: str = "1-1000", timeout: int = 1) -> str:
        """Execute port scan"""
        try:
            open_ports = []
            port_range = self._parse_port_range(ports)
            
            for port in port_range[:100]:  # Limit to first 100 ports for demo
                if self._scan_port(target, port, timeout):
                    service = self._identify_service(port)
                    open_ports.append({
                        "port": port,
                        "service": service,
                        "status": "open"
                    })
            
            return json.dumps({
                "target": target,
                "open_ports": open_ports,
                "total_scanned": len(port_range[:100])
            })
        except Exception as e:
            return json.dumps({"error": str(e)})
    
    def _parse_port_range(self, ports: str) -> List[int]:
        """Parse port range string"""
        if "-" in ports:
            start, end = map(int, ports.split("-"))
            return list(range(start, min(end + 1, 65536)))
        else:
            return [int(ports)]
    
    def _scan_port(self, target: str, port: int, timeout: int) -> bool:
        """Scan a single port"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((target, port))
            sock.close()
            return result == 0
        except:
            return False
    
    def _identify_service(self, port: int) -> str:
        """Identify common services by port"""
        common_ports = {
            21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
            53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP",
            443: "HTTPS", 993: "IMAPS", 995: "POP3S",
            3389: "RDP", 5432: "PostgreSQL", 3306: "MySQL",
            27017: "MongoDB", 6379: "Redis"
        }
        return common_ports.get(port, "Unknown")

class ServiceDetectionTool(BaseTool):
    """Tool for detecting services and versions"""
    
    name: str = "Service Detection"
    description: str = "Detect services and versions running on open ports"
    
    def _run(self, target: str, port: int) -> str:
        """Detect service on specific port"""
        try:
            # Simple banner grabbing
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((target, port))
            
            # Send basic HTTP request for web services
            if port in [80, 443, 8080, 8443]:
                sock.send(b"GET / HTTP/1.1\r\nHost: " + target.encode() + b"\r\n\r\n")
            
            banner = sock.recv(1024).decode('utf-8', errors='ignore')
            sock.close()
            
            return json.dumps({
                "port": port,
                "banner": banner,
                "service_detected": True
            })
        except Exception as e:
            return json.dumps({
                "port": port,
                "error": str(e),
                "service_detected": False
            })

class NetworkScannerAgent(BaseAgent):
    """Agent responsible for network scanning and reconnaissance"""
    
    def __init__(self):
        super().__init__(
            name="NetworkScanner",
            role="Network Security Scanner",
            goal="Perform comprehensive network reconnaissance to identify open ports, services, and potential attack vectors",
            backstory="""You are an expert network security scanner with deep knowledge of network protocols, 
            port scanning techniques, and service detection. You excel at gathering information about target 
            systems while remaining stealthy and efficient. Your scans provide the foundation for further 
            security assessment activities."""
        )
        self.tools = self.get_tools()
        self.create_agent()
    
    def get_tools(self) -> List:
        """Get network scanning tools"""
        return [
            PortScannerTool(),
            ServiceDetectionTool()
        ]
    
    def create_task(self, target: str, ports: str = "1-1000", scan_type: str = "basic") -> Task:
        """Create network scanning task"""
        task_description = f"""
        Perform a comprehensive network scan of target {target} with the following requirements:
        
        1. **Port Scanning:**
           - Scan ports {ports} on target {target}
           - Identify all open ports and their status
           - Use appropriate timing and stealth techniques
        
        2. **Service Detection:**
           - For each open port, attempt to identify the running service
           - Gather service banners and version information where possible
           - Note any unusual or non-standard services
        
        3. **Analysis:**
           - Categorize services by function (web, database, etc.)
           - Identify potentially vulnerable or misconfigured services
           - Note any services running on non-standard ports
        
        4. **Reporting:**
           - Provide a structured summary of findings
           - Include recommendations for further investigation
           - Highlight any immediate security concerns
        
        Target: {target}
        Port Range: {ports}
        Scan Type: {scan_type}
        
        Return your findings in a structured format that can be used by other security agents.
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="Structured network scan results with open ports, services, and security recommendations"
        )
    
    async def perform_scan(self, target: str, ports: str = "1-1000") -> Dict[str, Any]:
        """Perform network scan asynchronously"""
        try:
            # Create and execute the scanning task
            task = self.create_task(target, ports)
            result = self.execute_task(task)
            
            if result["success"]:
                # Parse and structure the results
                scan_results = {
                    "target": target,
                    "scan_type": "network_scan",
                    "timestamp": "2025-01-08T12:00:00Z",  # This should use actual timestamp
                    "open_ports": [],
                    "services": {},
                    "summary": {
                        "total_ports_scanned": 0,
                        "open_ports_found": 0,
                        "services_identified": 0
                    }
                }
                
                return scan_results
            else:
                raise Exception(result.get("error", "Network scan failed"))
                
        except Exception as e:
            self.logger.error(f"Network scan failed: {e}")
            raise e
