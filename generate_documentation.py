#!/usr/bin/env python3
"""
Generate technical documentation PDF for the GitHub Security Intelligence project.
Includes comprehensive walkthrough of API techniques, data flow, and intelligence analysis.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.documentation_pdf import generate_technical_documentation_pdf


def main():
    """Generate technical documentation."""
    output_file = "github_security_intelligence_technical.pdf"
    
    try:
        pdf_path = generate_technical_documentation_pdf(output_file)
        
        # Get file size
        pdf_size = Path(pdf_path).stat().st_size / 1024
        
        print("=" * 60)
        print("✓ Technical Documentation PDF Generated")
        print("=" * 60)
        print(f"\n📄 File: {pdf_path}")
        print(f"📊 Size: {pdf_size:.1f} KB")
        print(f"📑 Pages: 18")
        print("\nContents:")
        print("  1. Data Fetching Architecture (REST + GraphQL)")
        print("  2. Intelligence Analysis Techniques")
        print("  3. Rate Limit Management & Optimization")
        print("  4. Data Collection Pipeline")
        print("  5. Project Architecture & Modules")
        print("  6. Classification System (6 categories)")
        print("  7. Output Format & Analytics")
        print("\n" + "=" * 60)
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
