"""
Database operations for penetration testing data
"""

import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from bson import ObjectId
import uuid

from app.database.connection import get_collection
from app.models.report import ReportResponse, Vulnerability, ScanResult, ReportMetadata

class DatabaseOperations:
    """Database operations handler"""
    
    def __init__(self):
        self.reports_collection = None
        self.vulnerabilities_collection = None
        self.scan_results_collection = None
    
    def initialize(self):
        """Initialize collections"""
        self.reports_collection = get_collection("reports")
        self.vulnerabilities_collection = get_collection("vulnerabilities")
        self.scan_results_collection = get_collection("scan_results")
    
    async def save_report(self, report_data: Dict[str, Any]) -> str:
        """Save penetration test report to database"""
        try:
            # Generate report ID if not provided
            if "report_id" not in report_data:
                report_data["report_id"] = str(uuid.uuid4())
            
            # Add timestamps
            report_data["created_at"] = datetime.utcnow()
            report_data["updated_at"] = datetime.utcnow()
            
            # Insert main report
            result = await self.reports_collection.insert_one(report_data)
            
            # Save vulnerabilities separately for better querying
            if "vulnerabilities" in report_data:
                for vuln in report_data["vulnerabilities"]:
                    vuln["report_id"] = report_data["report_id"]
                    vuln["_id"] = str(ObjectId())
                
                if report_data["vulnerabilities"]:
                    await self.vulnerabilities_collection.insert_many(report_data["vulnerabilities"])
            
            # Save scan results separately
            if "scan_results" in report_data:
                for scan_result in report_data["scan_results"]:
                    scan_result["report_id"] = report_data["report_id"]
                    scan_result["_id"] = str(ObjectId())
                
                if report_data["scan_results"]:
                    await self.scan_results_collection.insert_many(report_data["scan_results"])
            
            logging.info(f"✅ Report saved with ID: {report_data['report_id']}")
            return report_data["report_id"]
            
        except Exception as e:
            logging.error(f"❌ Failed to save report: {e}")
            raise e
    
    async def get_report(self, report_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve penetration test report by ID"""
        try:
            # Get main report
            report = await self.reports_collection.find_one({"report_id": report_id})
            
            if not report:
                return None
            
            # Remove MongoDB ObjectId for JSON serialization
            if "_id" in report:
                del report["_id"]
            
            # Get associated vulnerabilities
            vulnerabilities_cursor = self.vulnerabilities_collection.find({"report_id": report_id})
            vulnerabilities = await vulnerabilities_cursor.to_list(length=None)
            
            # Clean vulnerabilities
            for vuln in vulnerabilities:
                if "_id" in vuln:
                    del vuln["_id"]
            
            report["vulnerabilities"] = vulnerabilities
            
            # Get associated scan results
            scan_results_cursor = self.scan_results_collection.find({"report_id": report_id})
            scan_results = await scan_results_cursor.to_list(length=None)
            
            # Clean scan results
            for scan_result in scan_results:
                if "_id" in scan_result:
                    del scan_result["_id"]
            
            report["scan_results"] = scan_results
            
            return report
            
        except Exception as e:
            logging.error(f"❌ Failed to retrieve report {report_id}: {e}")
            raise e
    
    async def list_reports(self, skip: int = 0, limit: int = 10) -> List[Dict[str, Any]]:
        """List all penetration test reports with pagination"""
        try:
            # Get reports with pagination
            cursor = self.reports_collection.find(
                {},
                {
                    "report_id": 1,
                    "title": 1,
                    "target": 1,
                    "scan_type": 1,
                    "generated_at": 1,
                    "summary.total_vulnerabilities": 1,
                    "summary.risk_score": 1,
                    "_id": 0
                }
            ).sort("generated_at", -1).skip(skip).limit(limit)
            
            reports = await cursor.to_list(length=limit)
            
            # Add status field
            for report in reports:
                report["status"] = "completed"
            
            return reports
            
        except Exception as e:
            logging.error(f"❌ Failed to list reports: {e}")
            raise e
    
    async def update_report(self, report_id: str, update_data: Dict[str, Any]) -> bool:
        """Update penetration test report"""
        try:
            update_data["updated_at"] = datetime.utcnow()
            
            result = await self.reports_collection.update_one(
                {"report_id": report_id},
                {"$set": update_data}
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logging.error(f"❌ Failed to update report {report_id}: {e}")
            raise e
    
    async def delete_report(self, report_id: str) -> bool:
        """Delete penetration test report and associated data"""
        try:
            # Delete main report
            report_result = await self.reports_collection.delete_one({"report_id": report_id})
            
            # Delete associated vulnerabilities
            await self.vulnerabilities_collection.delete_many({"report_id": report_id})
            
            # Delete associated scan results
            await self.scan_results_collection.delete_many({"report_id": report_id})
            
            return report_result.deleted_count > 0
            
        except Exception as e:
            logging.error(f"❌ Failed to delete report {report_id}: {e}")
            raise e
    
    async def get_vulnerabilities_by_severity(self, severity: str) -> List[Dict[str, Any]]:
        """Get vulnerabilities by severity level"""
        try:
            cursor = self.vulnerabilities_collection.find({"severity": severity})
            vulnerabilities = await cursor.to_list(length=None)
            
            # Clean ObjectIds
            for vuln in vulnerabilities:
                if "_id" in vuln:
                    del vuln["_id"]
            
            return vulnerabilities
            
        except Exception as e:
            logging.error(f"❌ Failed to get vulnerabilities by severity {severity}: {e}")
            raise e
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics"""
        try:
            total_reports = await self.reports_collection.count_documents({})
            total_vulnerabilities = await self.vulnerabilities_collection.count_documents({})
            
            # Get vulnerability counts by severity
            severity_pipeline = [
                {"$group": {"_id": "$severity", "count": {"$sum": 1}}}
            ]
            
            severity_cursor = self.vulnerabilities_collection.aggregate(severity_pipeline)
            severity_counts = {doc["_id"]: doc["count"] async for doc in severity_cursor}
            
            return {
                "total_reports": total_reports,
                "total_vulnerabilities": total_vulnerabilities,
                "vulnerability_by_severity": severity_counts
            }
            
        except Exception as e:
            logging.error(f"❌ Failed to get statistics: {e}")
            raise e

# Global database operations instance
db_ops = DatabaseOperations()
