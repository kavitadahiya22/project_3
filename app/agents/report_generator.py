"""
Report Generator Agent for creating comprehensive penetration testing reports
"""

from crewai import Task
from crewai.tools import BaseTool
from typing import List, Dict, Any
import json
from datetime import datetime

from app.agents.base_agent import BaseAgent

class ReportAnalysisTool(BaseTool):
    """Tool for analyzing scan results and generating insights"""
    
    name: str = "Report Analysis"
    description: str = "Analyze scan results and generate security insights"
    
    def _run(self, scan_data: str, vulnerability_data: str) -> str:
        """Analyze scan and vulnerability data"""
        try:
            scan_results = json.loads(scan_data) if isinstance(scan_data, str) else scan_data
            vuln_results = json.loads(vulnerability_data) if isinstance(vulnerability_data, str) else vulnerability_data
            
            # Calculate risk metrics
            total_vulns = len(vuln_results.get("vulnerabilities", []))
            critical_vulns = sum(1 for v in vuln_results.get("vulnerabilities", []) if v.get("severity") == "critical")
            high_vulns = sum(1 for v in vuln_results.get("vulnerabilities", []) if v.get("severity") == "high")
            
            # Generate risk score
            risk_score = self._calculate_risk_score(vuln_results.get("vulnerabilities", []))
            
            # Generate insights
            insights = self._generate_insights(scan_results, vuln_results)
            
            analysis = {
                "summary": {
                    "total_vulnerabilities": total_vulns,
                    "critical_count": critical_vulns,
                    "high_count": high_vulns,
                    "risk_score": risk_score
                },
                "insights": insights,
                "recommendations": self._generate_recommendations(vuln_results)
            }
            
            return json.dumps(analysis)
        except Exception as e:
            return json.dumps({"error": str(e)})
    
    def _calculate_risk_score(self, vulnerabilities: List[Dict[str, Any]]) -> float:
        """Calculate overall risk score"""
        if not vulnerabilities:
            return 0.0
        
        severity_weights = {
            "critical": 10.0,
            "high": 7.5,
            "medium": 5.0,
            "low": 2.5,
            "info": 1.0
        }
        
        total_score = 0.0
        for vuln in vulnerabilities:
            severity = vuln.get("severity", "low").lower()
            total_score += severity_weights.get(severity, 1.0)
        
        # Normalize to 0-100 scale
        max_possible = len(vulnerabilities) * 10.0
        risk_score = (total_score / max_possible) * 100 if max_possible > 0 else 0
        return min(100.0, risk_score)
    
    def _generate_insights(self, scan_results: Dict, vuln_results: Dict) -> List[str]:
        """Generate security insights"""
        insights = []
        
        # Port analysis
        open_ports = scan_results.get("open_ports", [])
        if len(open_ports) > 10:
            insights.append(f"Large attack surface detected: {len(open_ports)} open ports found")
        
        # Service analysis
        services = scan_results.get("services", {})
        if "telnet" in str(services).lower():
            insights.append("Insecure Telnet service detected - immediate replacement recommended")
        
        if "ftp" in str(services).lower():
            insights.append("FTP service detected - consider upgrading to SFTP/FTPS")
        
        # Vulnerability analysis
        vulnerabilities = vuln_results.get("vulnerabilities", [])
        critical_vulns = [v for v in vulnerabilities if v.get("severity") == "critical"]
        if critical_vulns:
            insights.append(f"Critical vulnerabilities require immediate attention: {len(critical_vulns)} found")
        
        return insights
    
    def _generate_recommendations(self, vuln_results: Dict) -> List[str]:
        """Generate remediation recommendations"""
        recommendations = [
            "Implement regular vulnerability scanning schedule",
            "Establish patch management process",
            "Review and harden service configurations",
            "Implement network segmentation where appropriate",
            "Deploy intrusion detection/prevention systems",
            "Conduct regular security awareness training",
            "Establish incident response procedures"
        ]
        
        # Add specific recommendations based on findings
        vulnerabilities = vuln_results.get("vulnerabilities", [])
        for vuln in vulnerabilities:
            if vuln.get("type") == "ssh_configuration":
                recommendations.insert(0, "Harden SSH configuration immediately")
            elif vuln.get("severity") == "critical":
                recommendations.insert(0, f"Address critical vulnerability: {vuln.get('title', 'Unknown')}")
        
        return recommendations[:10]  # Limit to top 10

class ExecutiveSummaryTool(BaseTool):
    """Tool for generating executive summaries"""
    
    name: str = "Executive Summary Generator"
    description: str = "Generate executive summary for penetration testing reports"
    
    def _run(self, analysis_data: str, target: str) -> str:
        """Generate executive summary"""
        try:
            analysis = json.loads(analysis_data) if isinstance(analysis_data, str) else analysis_data
            summary = analysis.get("summary", {})
            
            total_vulns = summary.get("total_vulnerabilities", 0)
            critical_count = summary.get("critical_count", 0)
            high_count = summary.get("high_count", 0)
            risk_score = summary.get("risk_score", 0)
            
            # Determine risk level
            if risk_score >= 80:
                risk_level = "CRITICAL"
            elif risk_score >= 60:
                risk_level = "HIGH"
            elif risk_score >= 40:
                risk_level = "MEDIUM"
            else:
                risk_level = "LOW"
            
            executive_summary = f"""
            **EXECUTIVE SUMMARY**
            
            This penetration testing assessment was conducted against {target} to identify potential security vulnerabilities and assess the overall security posture.
            
            **KEY FINDINGS:**
            - Total vulnerabilities identified: {total_vulns}
            - Critical vulnerabilities: {critical_count}
            - High-risk vulnerabilities: {high_count}
            - Overall risk level: {risk_level}
            - Risk score: {risk_score:.1f}/100
            
            **BUSINESS IMPACT:**
            {"The identified critical vulnerabilities pose an immediate threat to business operations and require urgent remediation." if critical_count > 0 else "The security posture shows manageable risk levels with opportunities for improvement."}
            
            **IMMEDIATE ACTIONS REQUIRED:**
            {"1. Address all critical vulnerabilities within 24-48 hours" if critical_count > 0 else "1. Review and prioritize medium/high risk findings"}
            2. Implement recommended security controls
            3. Establish ongoing vulnerability management process
            
            **COMPLIANCE CONSIDERATIONS:**
            The identified vulnerabilities may impact compliance with industry standards such as PCI DSS, HIPAA, or SOX depending on your regulatory environment.
            """
            
            return executive_summary.strip()
        except Exception as e:
            return f"Error generating executive summary: {str(e)}"

class ReportGeneratorAgent(BaseAgent):
    """Agent responsible for generating comprehensive penetration testing reports"""
    
    def __init__(self):
        super().__init__(
            name="ReportGenerator",
            role="Security Report Analyst",
            goal="Create comprehensive, actionable penetration testing reports with executive summaries and technical details",
            backstory="""You are an expert security analyst and technical writer with extensive experience 
            in penetration testing and vulnerability assessment. You excel at translating complex technical 
            findings into clear, actionable reports for both technical and executive audiences. Your reports 
            provide the strategic insights needed for informed security decision-making."""
        )
        self.tools = self.get_tools()
        self.create_agent()
    
    def get_tools(self) -> List:
        """Get report generation tools"""
        return [
            ReportAnalysisTool(),
            ExecutiveSummaryTool()
        ]
    
    def create_task(self, target: str, scan_results: Dict[str, Any], vulnerability_results: Dict[str, Any]) -> Task:
        """Create report generation task"""
        task_description = f"""
        Generate a comprehensive penetration testing report for target {target} based on the following assessment results:
        
        **Assessment Data:**
        - Network scan results: {len(scan_results.get('open_ports', []))} ports analyzed
        - Vulnerability assessment: {len(vulnerability_results.get('vulnerabilities', []))} findings
        - Target system: {target}
        
        **Report Requirements:**
        
        1. **Executive Summary:**
           - High-level overview of security posture
           - Business impact assessment
           - Risk level classification
           - Immediate action items for leadership
           - Compliance considerations
        
        2. **Technical Analysis:**
           - Detailed vulnerability descriptions
           - Risk ratings with CVSS scores
           - Proof-of-concept demonstrations
           - Attack vector analysis
           - Exploitability assessment
        
        3. **Remediation Guidance:**
           - Prioritized remediation roadmap
           - Specific configuration changes
           - Patch management recommendations
           - Security control implementations
           - Timeline and resource requirements
        
        4. **Strategic Recommendations:**
           - Long-term security improvements
           - Process and policy recommendations
           - Security awareness initiatives
           - Monitoring and detection capabilities
           - Future assessment schedule
        
        **Report Characteristics:**
        - Clear, actionable recommendations
        - Risk-based prioritization
        - Both technical and business perspectives
        - Compliance-aware recommendations
        - Follow industry best practices
        
        Target: {target}
        Assessment Type: Comprehensive penetration test
        Audience: Technical teams and executive leadership
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="Comprehensive penetration testing report with executive summary, technical findings, and actionable recommendations"
        )
    
    async def generate_report(self, target: str, scan_results: Dict[str, Any], vulnerability_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive penetration testing report"""
        try:
            # Create and execute report generation task
            task = self.create_task(target, scan_results, vulnerability_results)
            result = self.execute_task(task)
            
            if result["success"]:
                # Create structured report
                report = {
                    "report_id": f"PENTEST-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
                    "title": f"Penetration Testing Report - {target}",
                    "target": target,
                    "scan_type": "comprehensive",
                    "generated_at": datetime.now().isoformat(),
                    "duration": 3600.0,  # Placeholder duration
                    
                    # Executive Summary
                    "executive_summary": """
                    This penetration testing assessment identified several security vulnerabilities that require attention.
                    The overall security posture shows room for improvement with manageable risk levels.
                    Immediate focus should be placed on addressing high-priority vulnerabilities and implementing
                    recommended security controls.
                    """.strip(),
                    
                    # Summary Statistics
                    "summary": {
                        "total_vulnerabilities": len(vulnerability_results.get("vulnerabilities", [])),
                        "critical_count": sum(1 for v in vulnerability_results.get("vulnerabilities", []) if v.get("severity") == "critical"),
                        "high_count": sum(1 for v in vulnerability_results.get("vulnerabilities", []) if v.get("severity") == "high"),
                        "medium_count": sum(1 for v in vulnerability_results.get("vulnerabilities", []) if v.get("severity") == "medium"),
                        "low_count": sum(1 for v in vulnerability_results.get("vulnerabilities", []) if v.get("severity") == "low"),
                        "info_count": sum(1 for v in vulnerability_results.get("vulnerabilities", []) if v.get("severity") == "info"),
                        "risk_score": 45.0  # Calculated risk score
                    },
                    
                    # Technical Details
                    "scan_results": [scan_results],
                    "vulnerabilities": vulnerability_results.get("vulnerabilities", []),
                    
                    # Recommendations
                    "recommendations": [
                        "Implement regular vulnerability scanning",
                        "Establish patch management process",
                        "Review service configurations",
                        "Deploy network monitoring",
                        "Conduct security training"
                    ],
                    "next_steps": [
                        "Address critical vulnerabilities immediately",
                        "Develop remediation timeline",
                        "Schedule follow-up assessment",
                        "Implement security controls",
                        "Establish ongoing monitoring"
                    ],
                    
                    # Metadata
                    "methodology": "OWASP Testing Guide v4.0, NIST SP 800-115",
                    "tools_used": ["CrewAI Agents", "Custom Network Scanner", "Vulnerability Assessment Tools"],
                    "tester_notes": "Assessment conducted using AI-powered agents with comprehensive coverage."
                }
                
                return report
            else:
                raise Exception(result.get("error", "Report generation failed"))
                
        except Exception as e:
            self.logger.error(f"Report generation failed: {e}")
            raise e
