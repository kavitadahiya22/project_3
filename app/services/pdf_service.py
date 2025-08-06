"""
PDF Service for generating comprehensive penetration testing reports
"""

import logging
import os
from typing import Dict, Any, List
import asyncio
from concurrent.futures import ThreadPoolExecutor
from reportlab.platypus.flowables import Flowable

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER

from app.config import settings

class PDFService:
    """Service for generating PDF reports"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom styles for PDF generation"""
        # Custom title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            textColor=colors.darkblue,
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Custom heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.darkred,
            spaceAfter=12,
            spaceBefore=12
        ))
        
        # Custom subheading style
        self.styles.add(ParagraphStyle(
            name='CustomSubheading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.darkblue,
            spaceAfter=8,
            spaceBefore=8
        ))
        
        # Risk styles
        self.styles.add(ParagraphStyle(
            name='CriticalRisk',
            parent=self.styles['Normal'],
            textColor=colors.red,
            fontSize=12,
            spaceAfter=6
        ))
        
        self.styles.add(ParagraphStyle(
            name='HighRisk',
            parent=self.styles['Normal'],
            textColor=colors.orange,
            fontSize=12,
            spaceAfter=6
        ))
        
        self.styles.add(ParagraphStyle(
            name='MediumRisk',
            parent=self.styles['Normal'],
            textColor=colors.blue,
            fontSize=12,
            spaceAfter=6
        ))
    
    async def generate_report_pdf(self, report_data: Dict[str, Any]) -> str:
        """Generate PDF report asynchronously"""
        try:
            loop = asyncio.get_event_loop()
            pdf_path = await loop.run_in_executor(
                self.executor,
                self._generate_pdf_sync,
                report_data
            )
            return pdf_path
        except Exception as e:
            self.logger.error(f"❌ PDF generation failed: {e}")
            raise e
    
    def _generate_pdf_sync(self, report_data: Dict[str, Any]) -> str:
        """Generate PDF report synchronously"""
        try:
            # Setup file path
            report_id = report_data.get("report_id", "unknown")
            filename = f"pentest_report_{report_id}.pdf"
            pdf_path = os.path.join(settings.REPORTS_DIR, filename)
            
            # Create PDF document
            doc = SimpleDocTemplate(
                pdf_path,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Build story (content)
            story = []
            
            # Add title page
            story.extend(self._create_title_page(report_data))
            story.append(PageBreak())
            
            # Add executive summary
            story.extend(self._create_executive_summary(report_data))
            story.append(PageBreak())
            
            # Add technical findings
            story.extend(self._create_technical_findings(report_data))
            story.append(PageBreak())
            
            # Add vulnerability details
            story.extend(self._create_vulnerability_details(report_data))
            story.append(PageBreak())
            
            # Add recommendations
            story.extend(self._create_recommendations(report_data))
            
            # Add appendices
            story.extend(self._create_appendices(report_data))
            
            # Build PDF
            doc.build(story)
            
            self.logger.info(f"✅ PDF report generated: {pdf_path}")
            return pdf_path
            
        except Exception as e:
            self.logger.error(f"❌ PDF generation failed: {e}")
            raise e
    def _create_title_page(self, report_data: Dict[str, Any]) -> List[Flowable]:
    def _create_title_page(self, report_data: Dict[str, Any]) -> List:
        """Create title page"""
        elements = []
        
        # Main title
        title = Paragraph(
            report_data.get("title", "Penetration Testing Report"),
            self.styles['CustomTitle']
        )
        elements.append(title)
        elements.append(Spacer(1, 0.5*inch))
        
        # Target information
        target_info = f"""
        <b>Target:</b> {report_data.get('target', 'Unknown')}<br/>
        <b>Scan Type:</b> {report_data.get('scan_type', 'Comprehensive')}<br/>
        <b>Generated:</b> {report_data.get('generated_at', 'Unknown')}<br/>
        <b>Duration:</b> {report_data.get('duration', 0):.0f} seconds
        """
        target_para = Paragraph(target_info, self.styles['Normal'])
        elements.append(target_para)
        elements.append(Spacer(1, 1*inch))
        
        # Risk summary table
        summary = report_data.get("summary", {})
        risk_data = [
            ["Risk Level", "Count"],
            ["Critical", str(summary.get("critical_count", 0))],
            ["High", str(summary.get("high_count", 0))],
            ["Medium", str(summary.get("medium_count", 0))],
            ["Low", str(summary.get("low_count", 0))],
            ["Info", str(summary.get("info_count", 0))],
            ["Total", str(summary.get("total_vulnerabilities", 0))]
        ]
        
        risk_table = Table(risk_data, colWidths=[2*inch, 1*inch])
        risk_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(risk_table)
        elements.append(Spacer(1, 1*inch))
        
        # Risk score
        risk_score = summary.get("risk_score", 0)
        risk_color = self._get_risk_color(risk_score)
        
        risk_para = Paragraph(
            f"<b>Overall Risk Score: <font color='{risk_color}'>{risk_score:.1f}/100</font></b>",
            self.styles['Normal']
        )
        elements.append(risk_para)
        
        return elements
    
    def _create_executive_summary(self, report_data: Dict[str, Any]) -> List:
        """Create executive summary section"""
        elements = []
        
        # Section title
        title = Paragraph("Executive Summary", self.styles['CustomHeading'])
        elements.append(title)
        
        # Executive summary content
        exec_summary = report_data.get("executive_summary", "No executive summary available.")
        summary_para = Paragraph(exec_summary, self.styles['Normal'])
        elements.append(summary_para)
        elements.append(Spacer(1, 0.25*inch))
        
        # Key findings
        elements.append(Paragraph("Key Findings", self.styles['CustomSubheading']))
        
        summary = report_data.get("summary", {})
        findings_text = f"""
        • Total vulnerabilities identified: {summary.get('total_vulnerabilities', 0)}<br/>
        • Critical vulnerabilities requiring immediate attention: {summary.get('critical_count', 0)}<br/>
        • High-risk vulnerabilities: {summary.get('high_count', 0)}<br/>
        • Overall security risk score: {summary.get('risk_score', 0):.1f}/100
        """
        
        findings_para = Paragraph(findings_text, self.styles['Normal'])
        elements.append(findings_para)
        elements.append(Spacer(1, 0.25*inch))
        
        # Business impact
        elements.append(Paragraph("Business Impact", self.styles['CustomSubheading']))
        
        impact_text = """
        The identified vulnerabilities present varying levels of risk to business operations. 
        Critical and high-risk vulnerabilities should be addressed immediately to prevent 
        potential security breaches that could result in data loss, service disruption, 
        or regulatory compliance issues.
        """
        
        impact_para = Paragraph(impact_text, self.styles['Normal'])
        elements.append(impact_para)
        
        return elements
    
    def _create_technical_findings(self, report_data: Dict[str, Any]) -> List:
        """Create technical findings section"""
        elements = []
        
        # Section title
        title = Paragraph("Technical Findings", self.styles['CustomHeading'])
        elements.append(title)
        
        # Scan results summary
        scan_results = report_data.get("scan_results", [])
        if scan_results:
            elements.append(Paragraph("Network Scan Results", self.styles['CustomSubheading']))
            
            for scan_result in scan_results:
                target = scan_result.get("target", "Unknown")
                open_ports = scan_result.get("open_ports", [])
                
                scan_text = f"""
                <b>Target:</b> {target}<br/>
                <b>Open Ports Found:</b> {len(open_ports)}<br/>
                <b>Ports:</b> {', '.join(map(str, open_ports[:10]))}{'...' if len(open_ports) > 10 else ''}
                """
                
                scan_para = Paragraph(scan_text, self.styles['Normal'])
                elements.append(scan_para)
                elements.append(Spacer(1, 0.15*inch))
        
        return elements
    
    def _create_vulnerability_details(self, report_data: Dict[str, Any]) -> List:
        """Create vulnerability details section"""
        elements = []
        
        # Section title
        title = Paragraph("Vulnerability Details", self.styles['CustomHeading'])
        elements.append(title)
        
        vulnerabilities = report_data.get("vulnerabilities", [])
        
        if not vulnerabilities:
            no_vulns = Paragraph("No vulnerabilities found.", self.styles['Normal'])
            elements.append(no_vulns)
            return elements
        
        # Group vulnerabilities by severity
        severity_groups = {
            "critical": [],
            "high": [],
            "medium": [],
            "low": [],
            "info": []
        }
        
        for vuln in vulnerabilities:
            severity = vuln.get("severity", "low").lower()
            if severity in severity_groups:
                severity_groups[severity].append(vuln)
        
        # Add vulnerabilities by severity
        for severity, vulns in severity_groups.items():
            if not vulns:
                continue
            
            # Severity section
            severity_title = f"{severity.title()} Risk Vulnerabilities ({len(vulns)})"
            elements.append(Paragraph(severity_title, self.styles['CustomSubheading']))
            
            for i, vuln in enumerate(vulns, 1):
                # Vulnerability details
                vuln_title = f"{i}. {vuln.get('title', 'Unknown Vulnerability')}"
                vuln_para = Paragraph(vuln_title, self._get_severity_style(severity))
                elements.append(vuln_para)
                
                # Details
                details = f"""
                <b>Description:</b> {vuln.get('description', 'No description available')}<br/>
                <b>Type:</b> {vuln.get('type', 'Unknown')}<br/>
                <b>CVSS Score:</b> {vuln.get('cvss_score', 'N/A')}<br/>
                <b>Remediation:</b> {vuln.get('remediation', 'No remediation provided')}
                """
                
                details_para = Paragraph(details, self.styles['Normal'])
                elements.append(details_para)
                elements.append(Spacer(1, 0.15*inch))
        
        return elements
    
    def _create_recommendations(self, report_data: Dict[str, Any]) -> List:
        """Create recommendations section"""
        elements = []
        
        # Section title
        title = Paragraph("Recommendations", self.styles['CustomHeading'])
        elements.append(title)
        
        # General recommendations
        recommendations = report_data.get("recommendations", [])
        
        elements.append(Paragraph("Security Recommendations", self.styles['CustomSubheading']))
        
        for i, recommendation in enumerate(recommendations, 1):
            rec_text = f"{i}. {recommendation}"
            rec_para = Paragraph(rec_text, self.styles['Normal'])
            elements.append(rec_para)
            elements.append(Spacer(1, 0.1*inch))
        
        # Next steps
        next_steps = report_data.get("next_steps", [])
        if next_steps:
            elements.append(Spacer(1, 0.25*inch))
            elements.append(Paragraph("Next Steps", self.styles['CustomSubheading']))
            
            for i, step in enumerate(next_steps, 1):
                step_text = f"{i}. {step}"
                step_para = Paragraph(step_text, self.styles['Normal'])
                elements.append(step_para)
                elements.append(Spacer(1, 0.1*inch))
        
        return elements
    
    def _create_appendices(self, report_data: Dict[str, Any]) -> List:
        """Create appendices section"""
        elements = []
        
        elements.append(PageBreak())
        
        # Section title
        title = Paragraph("Appendices", self.styles['CustomHeading'])
        elements.append(title)
        
        # Methodology
        elements.append(Paragraph("A. Testing Methodology", self.styles['CustomSubheading']))
        methodology = report_data.get("methodology", "Standard penetration testing methodology")
        method_para = Paragraph(methodology, self.styles['Normal'])
        elements.append(method_para)
        elements.append(Spacer(1, 0.25*inch))
        
        # Tools used
        elements.append(Paragraph("B. Tools and Techniques", self.styles['CustomSubheading']))
        tools = report_data.get("tools_used", [])
        tools_text = "Tools used in this assessment:<br/>" + "<br/>".join([f"• {tool}" for tool in tools])
        tools_para = Paragraph(tools_text, self.styles['Normal'])
        elements.append(tools_para)
        
        return elements
    
    def _get_risk_color(self, risk_score: float) -> str:
        """Get color based on risk score"""
        if risk_score >= 80:
            return "red"
        elif risk_score >= 60:
            return "orange"
        elif risk_score >= 40:
            return "blue"
        else:
            return "green"
    
    def _get_severity_style(self, severity: str):
        """Get style based on severity"""
        style_map = {
            "critical": self.styles['CriticalRisk'],
            "high": self.styles['HighRisk'],
            "medium": self.styles['MediumRisk'],
            "low": self.styles['Normal'],
            "info": self.styles['Normal']
        }
        return style_map.get(severity.lower(), self.styles['Normal'])

# Global PDF service instance
pdf_service = PDFService()
