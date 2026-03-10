"""
PDF Report Generator for GitHub Security Intelligence Data.
Converts JSON output to professional PDF reports.
"""
import json
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
    from reportlab.platypus import KeepTogether
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
except ImportError:
    raise ImportError("reportlab is required. Install with: pip install reportlab")


class GitSecPDFGenerator:
    """Generate professional PDF reports from GitHub Security Intelligence JSON."""
    
    def __init__(self, json_file: str, output_file: str = "github_security_intelligence.pdf"):
        """
        Initialize PDF generator.
        
        Args:
            json_file: Path to input JSON file
            output_file: Path to output PDF file
        """
        self.json_file = json_file
        self.output_file = output_file
        self.data = self._load_json()
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _load_json(self) -> Dict:
        """Load and parse JSON data."""
        try:
            with open(self.json_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"JSON file not found: {self.json_file}")
        except json.JSONDecodeError:
            raise ValueError(f"Invalid JSON file: {self.json_file}")
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles."""
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2c5aa0'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        self.subheading_style = ParagraphStyle(
            'CustomSubHeading',
            parent=self.styles['Heading3'],
            fontSize=11,
            textColor=colors.HexColor('#333333'),
            spaceAfter=8,
            fontName='Helvetica-Bold'
        )
        
        self.normal_style = ParagraphStyle(
            'CustomNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#333333'),
            spaceAfter=6
        )
        
        self.metric_style = ParagraphStyle(
            'Metric',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#555555'),
            spaceAfter=4
        )
    
    def generate(self):
        """Generate PDF report."""
        doc = SimpleDocTemplate(
            self.output_file,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        
        # Title Page
        story.extend(self._create_title_section())
        story.append(Spacer(1, 0.3*inch))
        
        # Summary Section
        story.extend(self._create_summary_section())
        story.append(Spacer(1, 0.3*inch))
        
        # Collection Metadata
        story.extend(self._create_metadata_section())
        story.append(Spacer(1, 0.3*inch))
        
        # Repositories Section
        if self.data.get("repositories"):
            story.append(PageBreak())
            story.extend(self._create_repositories_section())
        else:
            story.append(Paragraph("ℹ️ <b>No repositories collected</b>", self.normal_style))
            story.append(Paragraph("Run with <b>--interactive</b> or without flags to collect data.", self.metric_style))
        
        # Build PDF
        doc.build(story)
        print(f"✓ PDF generated: {self.output_file}")
    
    def _create_title_section(self) -> List:
        """Create title section."""
        story = []
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph(
            "GitHub Security Intelligence",
            self.title_style
        ))
        story.append(Paragraph(
            "Security Repository Analysis Report",
            ParagraphStyle('SubTitle', parent=self.styles['Normal'], fontSize=14, 
                          textColor=colors.HexColor('#666666'), alignment=TA_CENTER)
        ))
        story.append(Spacer(1, 0.2*inch))
        
        # Report metadata
        report_date = datetime.now().strftime("%B %d, %Y at %H:%M:%S")
        story.append(Paragraph(
            f"<b>Report Generated:</b> {report_date}",
            ParagraphStyle('Meta', parent=self.styles['Normal'], fontSize=10, alignment=TA_CENTER)
        ))
        
        return story
    
    def _create_summary_section(self) -> List:
        """Create summary statistics section."""
        story = []
        story.append(Paragraph("📊 Collection Summary", self.heading_style))
        
        total_repos = self.data.get("total_repositories", 0)
        collection_date = self.data.get("collection_date", "Unknown")
        collection_time = self.data.get("collection_time", "Unknown")
        
        # Summary table
        summary_data = [
            ["Metric", "Value"],
            ["Total Repositories Collected", str(total_repos)],
            ["Collection Date", collection_date],
            ["Collection Time", collection_time.split('T')[1][:8] if 'T' in collection_time else collection_time],
            ["Report Generated", datetime.now().strftime("%Y-%m-%d")],
        ]
        
        # Add rate limit info if available
        rate_limit = self.data.get("rate_limit", {})
        if rate_limit:
            summary_data.append(["API Rate Limit Remaining", str(rate_limit.get("remaining", "N/A"))])
            summary_data.append(["Authenticated", "Yes" if rate_limit.get("authenticated") else "No"])
        
        summary_table = Table(summary_data, colWidths=[2.5*inch, 3.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#cccccc')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        story.append(summary_table)
        return story
    
    def _create_metadata_section(self) -> List:
        """Create metadata section."""
        story = []
        story.append(Paragraph("ℹ️ Collection Configuration", self.heading_style))
        
        metadata_text = """
        <b>Project:</b> GitHub Security Intelligence Data Collector v2.1<br/>
        <b>Purpose:</b> Collect and analyze cybersecurity-related repositories from GitHub<br/>
        <b>Data Source:</b> GitHub API v3 (REST) and v4 (GraphQL)<br/>
        <b>Methodology:</b> Topic-based and keyword-based searches with time-based filtering<br/>
        <b>Analysis:</b> Risk assessment, trend detection, activity scoring, star velocity analysis
        """
        
        story.append(Paragraph(metadata_text, self.normal_style))
        
        return story
    
    def _create_repositories_section(self) -> List:
        """Create repositories section."""
        story = []
        story.append(Paragraph("📦 Collected Repositories", self.heading_style))
        
        repos = self.data.get("repositories", [])
        
        if not repos:
            story.append(Paragraph("No repositories to display", self.normal_style))
            return story
        
        # Create table for repositories
        table_data = [
            ["#", "Repository", "Owner", "Stars", "Category", "Status"]
        ]
        
        for idx, repo in enumerate(repos[:50], 1):  # Limit to 50 for PDF readability
            repo_name = repo.get("repository_name", "Unknown")
            owner = repo.get("owner_name", "Unknown")
            stars = str(repo.get("stars", 0))
            category = repo.get("category", "Unknown").replace("_", " ")
            
            # Status indicators
            risk = "🚩 Risk" if repo.get("risk_flag") else ""
            trend = "📈 Trend" if repo.get("trend_flag") else ""
            status = f"{risk} {trend}".strip()
            
            table_data.append([
                str(idx),
                repo_name[:30],
                owner[:20],
                stars,
                category[:15],
                status[:20]
            ])
        
        # Create table
        col_widths = [0.4*inch, 1.8*inch, 1.5*inch, 0.6*inch, 1.3*inch, 1.3*inch]
        repo_table = Table(table_data, colWidths=col_widths)
        repo_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        
        story.append(repo_table)
        
        if len(repos) > 50:
            story.append(Spacer(1, 0.2*inch))
            story.append(Paragraph(
                f"<i>Showing first 50 of {len(repos)} repositories. See JSON file for complete data.</i>",
                self.metric_style
            ))
        
        # Add detailed repo information
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph("Repository Details", self.subheading_style))
        
        for idx, repo in enumerate(repos[:10], 1):  # Show detailed view of first 10
            repo_name = repo.get("repository_name", "Unknown")
            owner = repo.get("owner_name", "Unknown")
            
            detail_text = f"""
            <b>{idx}. {repo_name}</b> (by {owner})<br/>
            {repo.get('description', 'No description')}<br/>
            Stars: {repo.get('stars', 0)} | 
            Forks: {repo.get('forks_count', 0)} | 
            Category: {repo.get('category', 'Unknown').replace('_', ' ')}<br/>
            Activity: {repo.get('activity_score', 'Unknown')} | 
            Risk: {'Yes 🚩' if repo.get('risk_flag') else 'No'} | 
            Trending: {'Yes 📈' if repo.get('trend_flag') else 'No'}<br/>
            """
            
            story.append(Paragraph(detail_text, self.metric_style))
            story.append(Spacer(1, 0.1*inch))
        
        if len(repos) > 10:
            story.append(Paragraph(
                f"<i>Detailed view limited to first 10 repositories. See JSON file for all {len(repos)} repositories.</i>",
                self.metric_style
            ))
        
        return story


def generate_pdf_report(json_file: str, output_file: Optional[str] = None) -> str:
    """
    Generate PDF report from JSON intelligence data.
    
    Args:
        json_file: Path to JSON file
        output_file: Output PDF path (default: github_security_intelligence.pdf)
        
    Returns:
        Path to generated PDF
    """
    if output_file is None:
        output_dir = Path(json_file).parent
        output_file = str(output_dir / "github_security_intelligence.pdf")
    
    generator = GitSecPDFGenerator(json_file, output_file)
    generator.generate()
    return output_file


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python pdf_generator.py <json_file> [output_pdf]")
        sys.exit(1)
    
    json_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        pdf_path = generate_pdf_report(json_file, output_file)
        print(f"✓ PDF Report generated: {pdf_path}")
    except Exception as e:
        print(f"✗ Error generating PDF: {e}")
        sys.exit(1)
