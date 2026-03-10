#!/usr/bin/env python3
"""
Standalone script to generate PDF reports from GitHub Security Intelligence JSON data.
Usage: ./pdf_report.py <json_file> [output.pdf]
"""
import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

from src.pdf_generator import generate_pdf_report


def main():
    """Generate PDF report from JSON file."""
    if len(sys.argv) < 2:
        print("Usage: python pdf_report.py <json_file> [output.pdf]")
        print("\nExamples:")
        print("  python pdf_report.py output/github_security_intelligence.json")
        print("  python pdf_report.py output/github_security_intelligence.json reports/report.pdf")
        sys.exit(1)
    
    json_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not Path(json_file).exists():
        print(f"✗ Error: JSON file not found: {json_file}")
        sys.exit(1)
    
    try:
        pdf_path = generate_pdf_report(json_file, output_file)
        print(f"✓ PDF Report generated successfully: {pdf_path}")
        
        # Show file details
        pdf_size = Path(pdf_path).stat().st_size / 1024
        print(f"📄 File size: {pdf_size:.1f} KB")
        
    except Exception as e:
        print(f"✗ Error generating PDF: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
