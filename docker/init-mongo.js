// MongoDB initialization script
db = db.getSiblingDB('pentest_db');

// Create collections with initial structure
db.createCollection('reports');
db.createCollection('vulnerabilities');
db.createCollection('scan_results');

// Create indexes for better performance
db.reports.createIndex({ "report_id": 1 }, { unique: true });
db.reports.createIndex({ "target": 1 });
db.reports.createIndex({ "generated_at": 1 });
db.reports.createIndex({ "scan_type": 1 });

db.vulnerabilities.createIndex({ "report_id": 1 });
db.vulnerabilities.createIndex({ "severity": 1 });
db.vulnerabilities.createIndex({ "type": 1 });

db.scan_results.createIndex({ "report_id": 1 });
db.scan_results.createIndex({ "target": 1 });
db.scan_results.createIndex({ "scan_timestamp": 1 });

// Insert sample data (optional)
db.reports.insertOne({
    "report_id": "SAMPLE-001",
    "title": "Sample Penetration Test Report",
    "target": "example.com",
    "scan_type": "comprehensive",
    "generated_at": new Date(),
    "summary": {
        "total_vulnerabilities": 0,
        "critical_count": 0,
        "high_count": 0,
        "medium_count": 0,
        "low_count": 0,
        "info_count": 0,
        "risk_score": 0
    },
    "status": "sample"
});

print("MongoDB initialization completed successfully!");
print("Collections created: reports, vulnerabilities, scan_results");
print("Indexes created for optimal performance");
print("Sample data inserted");
