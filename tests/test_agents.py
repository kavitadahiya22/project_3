"""
Test cases for CrewAI agents
"""

import pytest
import asyncio
from unittest.mock import Mock, patch

from app.agents.network_scanner import NetworkScannerAgent
from app.agents.vulnerability_scanner import VulnerabilityScannerAgent
from app.agents.report_generator import ReportGeneratorAgent

@pytest.fixture
def sample_scan_results():
    """Sample network scan results for testing"""
    return {
        "target": "127.0.0.1",
        "scan_type": "network_scan",
        "timestamp": "2025-01-08T12:00:00Z",
        "open_ports": [22, 80, 443],
        "services": {
            22: "SSH",
            80: "HTTP",
            443: "HTTPS"
        },
        "summary": {
            "total_ports_scanned": 100,
            "open_ports_found": 3,
            "services_identified": 3
        }
    }

@pytest.fixture
def sample_vulnerability_results():
    """Sample vulnerability results for testing"""
    return {
        "target": "127.0.0.1",
        "scan_type": "vulnerability_assessment",
        "timestamp": "2025-01-08T12:00:00Z",
        "vulnerabilities": [
            {
                "id": "VULN-001",
                "title": "SSH Service Configuration Review",
                "description": "SSH service detected - requires configuration review",
                "severity": "medium",
                "type": "configuration",
                "cvss_score": 5.3,
                "remediation": "Review SSH configuration for security best practices"
            }
        ],
        "summary": {
            "total_vulnerabilities": 1,
            "critical": 0,
            "high": 0,
            "medium": 1,
            "low": 0,
            "risk_score": 35.0
        }
    }

class TestNetworkScannerAgent:
    """Test cases for NetworkScannerAgent"""
    
    def test_agent_initialization(self):
        """Test agent initialization"""
        agent = NetworkScannerAgent()
        assert agent.name == "NetworkScanner"
        assert agent.role == "Network Security Scanner"
        assert agent.agent is not None
        assert len(agent.tools) > 0
    
    def test_create_task(self):
        """Test task creation"""
        agent = NetworkScannerAgent()
        task = agent.create_task("127.0.0.1", "1-100", "basic")
        
        assert task is not None
        assert "127.0.0.1" in task.description
        assert "1-100" in task.description
    
    @pytest.mark.asyncio
    async def test_perform_scan(self):
        """Test network scan performance"""
        agent = NetworkScannerAgent()
        
        # Mock the actual scanning to avoid network calls
        with patch.object(agent, 'execute_task') as mock_execute:
            mock_execute.return_value = {"success": True, "result": "scan completed"}
            
            result = await agent.perform_scan("127.0.0.1", "1-100")
            
            assert isinstance(result, dict)
            assert "target" in result
            assert result["target"] == "127.0.0.1"

class TestVulnerabilityScannerAgent:
    """Test cases for VulnerabilityScannerAgent"""
    
    def test_agent_initialization(self):
        """Test agent initialization"""
        agent = VulnerabilityScannerAgent()
        assert agent.name == "VulnerabilityScanner"
        assert agent.role == "Security Vulnerability Assessor"
        assert agent.agent is not None
        assert len(agent.tools) > 0
    
    def test_create_task(self, sample_scan_results):
        """Test vulnerability assessment task creation"""
        agent = VulnerabilityScannerAgent()
        task = agent.create_task("127.0.0.1", sample_scan_results, "comprehensive")
        
        assert task is not None
        assert "127.0.0.1" in task.description
        assert "comprehensive" in task.description
    
    @pytest.mark.asyncio
    async def test_perform_vulnerability_scan(self, sample_scan_results):
        """Test vulnerability scanning"""
        agent = VulnerabilityScannerAgent()
        
        # Mock the execution
        with patch.object(agent, 'execute_task') as mock_execute:
            mock_execute.return_value = {"success": True, "result": "vulnerabilities found"}
            
            result = await agent.perform_vulnerability_scan("127.0.0.1", sample_scan_results)
            
            assert isinstance(result, dict)
            assert "target" in result
            assert result["target"] == "127.0.0.1"

class TestReportGeneratorAgent:
    """Test cases for ReportGeneratorAgent"""
    
    def test_agent_initialization(self):
        """Test agent initialization"""
        agent = ReportGeneratorAgent()
        assert agent.name == "ReportGenerator"
        assert agent.role == "Security Report Analyst"
        assert agent.agent is not None
        assert len(agent.tools) > 0
    
    def test_create_task(self, sample_scan_results, sample_vulnerability_results):
        """Test report generation task creation"""
        agent = ReportGeneratorAgent()
        task = agent.create_task("127.0.0.1", sample_scan_results, sample_vulnerability_results)
        
        assert task is not None
        assert "127.0.0.1" in task.description
        assert "Executive Summary" in task.description
    
    @pytest.mark.asyncio
    async def test_generate_report(self, sample_scan_results, sample_vulnerability_results):
        """Test report generation"""
        agent = ReportGeneratorAgent()
        
        # Mock the execution
        with patch.object(agent, 'execute_task') as mock_execute:
            mock_execute.return_value = {"success": True, "result": "report generated"}
            
            result = await agent.generate_report("127.0.0.1", sample_scan_results, sample_vulnerability_results)
            
            assert isinstance(result, dict)
            assert "report_id" in result
            assert "title" in result
            assert "target" in result
            assert result["target"] == "127.0.0.1"

class TestAgentIntegration:
    """Integration tests for multiple agents"""
    
    @pytest.mark.asyncio
    async def test_full_pentest_workflow(self):
        """Test complete penetration testing workflow"""
        # Initialize agents
        network_scanner = NetworkScannerAgent()
        vuln_scanner = VulnerabilityScannerAgent()
        report_generator = ReportGeneratorAgent()
        
        target = "127.0.0.1"
        
        # Mock all agent executions
        with patch.object(network_scanner, 'execute_task') as mock_net, \
             patch.object(vuln_scanner, 'execute_task') as mock_vuln, \
             patch.object(report_generator, 'execute_task') as mock_report:
            
            mock_net.return_value = {"success": True, "result": "network scan completed"}
            mock_vuln.return_value = {"success": True, "result": "vulnerability scan completed"}
            mock_report.return_value = {"success": True, "result": "report generated"}
            
            # Step 1: Network scan
            scan_results = await network_scanner.perform_scan(target)
            assert scan_results["target"] == target
            
            # Step 2: Vulnerability assessment
            vuln_results = await vuln_scanner.perform_vulnerability_scan(target, scan_results)
            assert vuln_results["target"] == target
            
            # Step 3: Report generation
            report = await report_generator.generate_report(target, scan_results, vuln_results)
            assert report["target"] == target
            assert "report_id" in report
    
    def test_agent_error_handling(self):
        """Test agent error handling"""
        agent = NetworkScannerAgent()
        
        # Mock a failed task execution
        with patch.object(agent, 'execute_task') as mock_execute:
            mock_execute.return_value = {"success": False, "error": "Network unreachable"}
            
            task = agent.create_task("invalid-target", "1-100")
            result = agent.execute_task(task)
            
            assert result["success"] is False
            assert "error" in result

@pytest.mark.asyncio
async def test_concurrent_agent_execution():
    """Test concurrent execution of multiple agents"""
    agents = [
        NetworkScannerAgent(),
        VulnerabilityScannerAgent(),
        ReportGeneratorAgent()
    ]
    
    # Mock all executions
    tasks = []
    for agent in agents:
        with patch.object(agent, 'execute_task') as mock_execute:
            mock_execute.return_value = {"success": True, "result": f"{agent.name} completed"}
            task = agent.create_task("127.0.0.1")
            tasks.append(asyncio.create_task(
                asyncio.to_thread(agent.execute_task, task)
            ))
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # All tasks should complete
    for result in results:
        if isinstance(result, dict):
            assert result.get("success") is True
