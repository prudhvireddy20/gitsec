"""
Generate comprehensive technical documentation PDF for the GitHub Security Intelligence Project.
Includes architecture, data flow, API techniques, and intelligence analysis methods.
"""
from typing import List
from datetime import datetime

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import (
        SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, 
        PageBreak, KeepTogether
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
except ImportError:
    raise ImportError("reportlab is required. Install with: pip install reportlab")


class TechnicalDocumentationPDF:
    """Generate technical documentation PDF for GitHub Security Intelligence."""
    
    def __init__(self, output_file: str = "github_security_intelligence_technical.pdf"):
        """Initialize PDF generator."""
        self.output_file = output_file
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles."""
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=26,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        self.section_style = ParagraphStyle(
            'SectionHeading',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#2c5aa0'),
            spaceAfter=12,
            spaceBefore=18,
            fontName='Helvetica-Bold'
        )
        
        self.subsection_style = ParagraphStyle(
            'SubsectionHeading',
            parent=self.styles['Heading2'],
            fontSize=13,
            textColor=colors.HexColor('#333333'),
            spaceAfter=10,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        self.body_style = ParagraphStyle(
            'BodyText',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#333333'),
            spaceAfter=8,
            alignment=TA_JUSTIFY
        )
        
        self.code_style = ParagraphStyle(
            'Code',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#444444'),
            fontName='Courier',
            spaceAfter=6,
            leftIndent=20
        )
        
        self.bullet_style = ParagraphStyle(
            'Bullet',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#333333'),
            spaceAfter=6,
            leftIndent=20
        )
    
    def generate(self):
        """Generate complete technical documentation PDF."""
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
        story.extend(self._create_title_page())
        story.append(PageBreak())
        
        # Table of Contents
        story.extend(self._create_table_of_contents())
        story.append(PageBreak())
        
        # Part 1: Data Fetching Architecture
        story.extend(self._create_data_fetching_section())
        story.append(PageBreak())
        
        # Part 2: Intelligence Techniques
        story.extend(self._create_intelligence_section())
        story.append(PageBreak())
        
        # Part 3: Rate Limiting
        story.extend(self._create_rate_limiting_section())
        story.append(PageBreak())
        
        # Part 4: Data Collection Pipeline
        story.extend(self._create_pipeline_section())
        story.append(PageBreak())
        
        # Part 5: Project Architecture
        story.extend(self._create_architecture_section())
        story.append(PageBreak())
        
        # Part 6: Classification System
        story.extend(self._create_classification_section())
        story.append(PageBreak())
        
        # Part 7: Output & Analytics
        story.extend(self._create_output_section())
        
        # Build PDF
        doc.build(story)
        print(f"✓ Technical documentation PDF generated: {self.output_file}")
    
    def _create_title_page(self) -> List:
        """Create title page."""
        story = []
        story.append(Spacer(1, 1*inch))
        story.append(Paragraph(
            "GitHub Security Intelligence<br/>Data Collector",
            self.title_style
        ))
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph(
            "<b>Technical Documentation</b>",
            ParagraphStyle('SubTitle', parent=self.styles['Normal'], fontSize=16, 
                          textColor=colors.HexColor('#666666'), alignment=TA_CENTER)
        ))
        story.append(Spacer(1, 0.4*inch))
        
        # Key sections
        doc_content = """
        <b>Contents Include:</b><br/>
        • Data Fetching Architecture (REST + GraphQL)<br/>
        • Intelligence Analysis Techniques<br/>
        • Rate Limit Management & Throttling<br/>
        • Data Collection Pipeline & Flow<br/>
        • Project Architecture & Modules<br/>
        • Repository Classification System<br/>
        • Output Format & Analytics<br/>
        """
        story.append(Paragraph(doc_content, self.body_style))
        story.append(Spacer(1, 0.5*inch))
        
        # Metadata
        report_date = datetime.now().strftime("%B %d, %Y")
        story.append(Paragraph(
            f"<i>Version 2.1 | {report_date}</i>",
            ParagraphStyle('Meta', parent=self.styles['Normal'], fontSize=10, 
                          textColor=colors.HexColor('#999999'), alignment=TA_CENTER)
        ))
        
        return story
    
    def _create_table_of_contents(self) -> List:
        """Create table of contents."""
        story = []
        story.append(Paragraph("Table of Contents", self.section_style))
        
        toc_items = [
            "1. Data Fetching Architecture",
            "   1.1 Two-Tier API Strategy (REST + GraphQL)",
            "   1.2 REST API: Search & Discovery",
            "   1.3 GraphQL API: Batch Enrichment",
            "   1.4 Example Data Flow",
            "",
            "2. Intelligence Analysis Techniques",
            "   2.1 Star Velocity Analysis",
            "   2.2 Activity Scoring (Weighted System)",
            "   2.3 Fork-to-Star Ratio",
            "   2.4 Multi-Signal Trend Detection",
            "   2.5 Risk Classification",
            "",
            "3. Rate Limit Management",
            "   3.1 Rate Limit Tracking",
            "   3.2 Throttling Logic",
            "   3.3 API Call Optimization",
            "",
            "4. Data Collection Pipeline",
            "   4.1 Complete Flow Diagram",
            "   4.2 Phase-by-Phase Breakdown",
            "",
            "5. Project Architecture",
            "   5.1 Module Structure",
            "   5.2 Component Relationships",
            "",
            "6. Classification System",
            "   6.1 Category Detection",
            "   6.2 Risk Assessment",
            "",
            "7. Output Format & Analytics",
            "   7.1 JSON Structure",
            "   7.2 Intelligence Signals",
        ]
        
        for item in toc_items:
            if item.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7.")):
                story.append(Paragraph(item, self.subsection_style))
            elif item == "":
                story.append(Spacer(1, 0.1*inch))
            else:
                story.append(Paragraph(item, self.bullet_style))
        
        return story
    
    def _create_data_fetching_section(self) -> List:
        """Create data fetching architecture section."""
        story = []
        story.append(Paragraph("1. Data Fetching Architecture from GitHub API", self.section_style))
        
        story.append(Paragraph("1.1 Two-Tier API Strategy", self.subsection_style))
        
        content = """
        The project uses a <b>hybrid approach</b> combining REST API v3 and GraphQL API v4 for optimal 
        performance and coverage:<br/>
        <br/>
        <b>TIER 1: REST API (Search & Discovery)</b><br/>
        • Purpose: Find security repositories using keywords and topics<br/>
        • Endpoint: <font face="Courier">/search/repositories</font><br/>
        • Strength: Fast, simple search queries with GitHub's powerful search syntax<br/>
        • Rate Limits: 60 without token / 5,000 with token per hour<br/>
        <br/>
        <b>TIER 2: GraphQL API (Batch Enrichment)</b><br/>
        • Purpose: Fetch detailed nested data for multiple repos in single query<br/>
        • Endpoint: <font face="Courier">https://api.github.com/graphql</font><br/>
        • Strength: Batch queries reduce API calls dramatically<br/>
        • Rate Limits: 5,000 points per hour with token<br/>
        """
        story.append(Paragraph(content, self.body_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("1.2 REST API: Search & Discovery", self.subsection_style))
        
        rest_content = """
        <b>How it works:</b><br/>
        1. User provides search terms (topics: <font face="Courier">topic:cybersecurity</font> or keywords: <font face="Courier">"EDR bypass"</font>)<br/>
        2. Search query enhanced with GitHub syntax: <font face="Courier">query + stars:>10 + created:>YYYY-MM-DD</font><br/>
        3. REST API returns repository metadata (name, owner, stars, description, topics)<br/>
        4. Results paginated (up to 100 per page)<br/>
        5. Time-based filtering automatically applied based on user's timeframe selection<br/>
        <br/>
        <b>Example Query:</b><br/>
        <font face="Courier">/search/repositories?q="EDR bypass" stars:>10 created:>2026-02-25</font><br/>
        <br/>
        <b>Response Includes:</b><br/>
        • Repository name, owner, description<br/>
        • Star count, fork count, watchers<br/>
        • Topics, license, primary language<br/>
        • Creation date, last update date<br/>
        • Open issues count<br/>
        • Repository URL<br/>
        """
        story.append(Paragraph(rest_content, self.body_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("1.3 GraphQL API: Batch Enrichment", self.subsection_style))
        
        graphql_content = """
        <b>Batch Query Approach:</b><br/>
        Instead of making 30+ REST API calls per repository, GraphQL fetches everything in batches:<br/>
        <br/>
        <b>Single GraphQL Query retrieves (for 10 repos at once):</b><br/>
        • Languages used and byte counts<br/>
        • Release count and publish dates<br/>
        • Commit history (count and dates)<br/>
        • Branch information<br/>
        • Rate limit status<br/>
        <br/>
        <b>API Efficiency Gain:</b><br/>
        REST approach: 30+ separate API calls per repo<br/>
        GraphQL approach: 1 batch query for 10+ repos<br/>
        <b>Result: 97% reduction in API calls</b><br/>
        <br/>
        <b>Rate Limit Info:</b><br/>
        GraphQL returns rate limit metadata automatically in every response, allowing real-time tracking.
        """
        story.append(Paragraph(graphql_content, self.body_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("1.4 Example Data Flow: Single Repository", self.subsection_style))
        
        flow_content = """
        <b>Step 1: Search (REST API)</b><br/>
        Input: <font face="Courier">"EDR bypass" + stars:>10 + created:>2026-02-25</font><br/>
        GitHub API ↓<br/>
        Output: <font face="Courier">{name: "edr-breaker", owner: {login: "hacker-org"}, stars: 250, ...}</font><br/>
        <br/>
        <b>Step 2: Enrich (REST API - only if not throttling)</b><br/>
        <font face="Courier">GET /repos/hacker-org/edr-breaker/languages</font><br/>
        <font face="Courier">GET /repos/hacker-org/edr-breaker/contributors?per_page=1</font><br/>
        <font face="Courier">GET /repos/hacker-org/edr-breaker/releases</font><br/>
        Output: <font face="Courier">{primary_language: "Python", contributor_count: 8, release_count: 3, ...}</font><br/>
        <br/>
        <b>Step 3: Batch GraphQL (10 repos at once)</b><br/>
        Query aliases for 10 repos requesting languages, releases, commit history, branch info<br/>
        Output: Enriched metadata for all 10 repos in one call<br/>
        """
        story.append(Paragraph(flow_content, self.body_style))
        
        return story
    
    def _create_intelligence_section(self) -> List:
        """Create intelligence analysis section."""
        story = []
        story.append(Paragraph("2. Intelligence Analysis Techniques", self.section_style))
        
        story.append(Paragraph("2.1 Star Velocity Analysis", self.subsection_style))
        
        velocity_content = """
        <b>What it measures:</b> How fast a repository is gaining stars (growth momentum)<br/>
        <br/>
        <b>Calculations:</b><br/>
        • Weekly Growth % = ((current_stars - stars_7_days_ago) / stars_7_days_ago) × 100<br/>
        • Monthly Growth % = ((current_stars - stars_30_days_ago) / stars_30_days_ago) × 100<br/>
        • Daily Average = total_stars / days_since_creation<br/>
        <br/>
        <b>Velocity Categories:</b><br/>
        • <b>Rapid:</b> >50% weekly growth (explosive adoption)<br/>
        • <b>Fast:</b> 20-50% weekly growth (strong momentum)<br/>
        • <b>Moderate:</b> 5-20% weekly growth (steady growth)<br/>
        • <b>Stable:</b> <5% weekly growth (mature/stable)<br/>
        <br/>
        <b>Intelligence Value:</b><br/>
        Identifies emerging security tools and newly discovered vulnerabilities getting rapid adoption.
        """
        story.append(Paragraph(velocity_content, self.body_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("2.2 Activity Scoring (Weighted System)", self.subsection_style))
        
        activity_content = """
        <b>Purpose:</b> Comprehensive "health score" showing how active/maintained a repository is<br/>
        <br/>
        <b>Scoring Components (weighted):</b><br/>
        <br/>
        └─ <b>Recent Commits (35% weight)</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Within 3 days: +35 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Within 7 days: +30 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Within 14 days: +20 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;└─ Within 30 days: +10 points<br/>
        <br/>
        └─ <b>Contributor Count (30% weight)</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ ≥100 contributors: +30 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ ≥50 contributors: +25 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ ≥20 contributors: +20 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;└─ ≥3 contributors: +8 points<br/>
        <br/>
        └─ <b>Release Frequency (20% weight)</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ ≥20 releases: +20 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ ≥10 releases: +15 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ ≥5 releases: +12 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;└─ ≥2 releases: +8 points<br/>
        <br/>
        └─ <b>Star Momentum (15% weight)</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ ≥5000 stars: +15 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ ≥1000 stars: +12 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ ≥500 stars: +8 points<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;└─ ≥100 stars: +5 points<br/>
        <br/>
        <b>Final Score Interpretation:</b><br/>
        • <b>≥70:</b> "High" - Active & well-maintained<br/>
        • <b>35-70:</b> "Medium" - Moderate activity<br/>
        • <b><35:</b> "Low" - Inactive or early-stage<br/>
        """
        story.append(Paragraph(activity_content, self.body_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("2.3 Fork-to-Star Ratio Analysis", self.subsection_style))
        
        fork_content = """
        <b>What it measures:</b> How community is actually using the project<br/>
        <br/>
        <b>Calculation:</b> fork_count ÷ star_count = ratio<br/>
        <br/>
        <b>Interpretation:</b><br/>
        • <b>< 0.05:</b> Few forks relative to stars (spectators, not active users)<br/>
        • <b>0.05-0.25:</b> Healthy adoption (people using & modifying)<br/>
        • <b>0.25-0.4:</b> High hands-on engagement (active community)<br/>
        • <b>> 0.4:</b> Very high community contributions (heavily forked)<br/>
        <br/>
        <b>Risk Signal:</b><br/>
        Very low ratio (< 0.05) = "shiny but not used" - Popular but inactive in real usage
        """
        story.append(Paragraph(fork_content, self.body_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("2.4 Multi-Signal Trend Detection", self.subsection_style))
        
        trend_content = """
        <b>Repository is flagged as "trending" if ANY of these signals hit:</b><br/>
        <br/>
        <b>Signal 1: Young + Popular</b><br/>
        └─ Created within 30 days AND stars > 100<br/>
        └─ Indicates rapid adoption of new tool/discovery<br/>
        <br/>
        <b>Signal 2: High Growth Velocity</b><br/>
        └─ Weekly growth > 15%<br/>
        └─ Exponential interest spike<br/>
        <br/>
        <b>Signal 3: Emerging Keywords</b><br/>
        └─ Contains: "LLM security", "AI security", "supply chain attack"<br/>
        └─ Contains: "container escape", "EDR bypass", "zero day"<br/>
        └─ Indicates security landscape shifts<br/>
        <br/>
        <b>Signal 4: Fork Spike</b><br/>
        └─ Fork-to-star ratio > 0.4<br/>
        └─ Community heavily using/modifying<br/>
        """
        story.append(Paragraph(trend_content, self.body_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("2.5 Risk Classification", self.subsection_style))
        
        risk_content = """
        <b>Three types of risk detection:</b><br/>
        <br/>
        <b>Category Detection (What is the repo?)</b><br/>
        • Defensive_Tool ← "detection", "defense", "monitoring", "edr", "firewall", "waf"<br/>
        • Offensive_Research ← "exploit", "bypass", "rce", "payload", "attack"<br/>
        • Research_PoC ← "proof of concept", "poc", "demonstration"<br/>
        • Threat_Intelligence ← "threat", "ioc", "malware", "forensics", "analysis"<br/>
        • Security_Framework ← "framework", "platform", "orchestration"<br/>
        • Unknown ← Everything else<br/>
        <br/>
        <b>Risk Flag (Is it dangerous?)</b><br/>
        High-Risk Keywords: "exploit", "rce", "bypass", "zero day", "payload", "shellcode", "poc"<br/>
        <br/>
        Example: Repo named "apache-exploit-cve-2025-12345" → risk_flag = True
        """
        story.append(Paragraph(risk_content, self.body_style))
        
        return story
    
    def _create_rate_limiting_section(self) -> List:
        """Create rate limiting section."""
        story = []
        story.append(Paragraph("3. Rate Limit Management & Optimization", self.section_style))
        
        story.append(Paragraph("3.1 Rate Limit Tracking", self.subsection_style))
        
        tracking_content = """
        <b>GitHub API Rate Limits:</b><br/>
        • Without token: 60 REST requests/hour<br/>
        • With token: 5,000 REST requests/hour + 5,000 GraphQL points/hour<br/>
        <br/>
        <b>Tracking Implementation:</b><br/>
        1. Extract remaining quota from response headers: <font face="Courier">X-RateLimit-Remaining</font><br/>
        2. Extract reset time: <font face="Courier">X-RateLimit-Reset</font><br/>
        3. Store reset timestamp for countdown calculations<br/>
        4. Display real-time status during collection<br/>
        <br/>
        <b>Real-time Reporting:</b><br/>
        Project displays quota status throughout collection:<br/>
        <font face="Courier">Rate Limit Remaining: 4200/5000</font><br/>
        """
        story.append(Paragraph(tracking_content, self.body_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("3.2 Intelligent Throttling Logic", self.subsection_style))
        
        throttle_content = """
        <b>Throttling Activation:</b><br/>
        When remaining requests < 50 (10% of limit), enable throttling<br/>
        <br/>
        <b>Throttling Behavior:</b><br/>
        1. Skip extended API calls (languages, contributors, releases)<br/>
        2. Use only data from initial search response<br/>
        3. Calculate reset time from headers<br/>
        4. Wait until rate limit resets (max 60s wait)<br/>
        5. Resume collection after reset<br/>
        <br/>
        <b>Smart Reduction:</b><br/>
        • Conditional data fetching: Check rate limit before each API call<br/>
        • If throttling: Skip enrichment calls, use defaults<br/>
        • If sufficient quota: Fetch full extended data<br/>
        <br/>
        <b>Result:</b><br/>
        Projects never gets blocked by API rate limits - automatically adapts collection strategy.
        """
        story.append(Paragraph(throttle_content, self.body_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("3.3 API Call Optimization", self.subsection_style))
        
        optimization_content = """
        <b>REST API Usage Optimization:</b><br/>
        • Search endpoint most efficient: Returns 100 repos per call<br/>
        • Only fetch detailed data if rate limit allows<br/>
        • Use per_page=1 for contributor count (fast, minimal bandwidth)<br/>
        • Cache results to avoid duplicate searches<br/>
        <br/>
        <b>GraphQL Optimization:</b><br/>
        • Batch 10 repositories per query (optimal balance)<br/>
        • Single query gets data that would require 4+ REST calls<br/>
        • Aliases enable querying multiple repos in one request<br/>
        <br/>
        <b>Deduplication:</b><br/>
        • Track (owner_name, repository_name) pairs to prevent duplicates<br/>
        • Save API calls by skipping already-seen repos<br/>
        <br/>
        <b>Overall Impact:</b><br/>
        Average collection uses only 5-10% of hourly quota, allowing multiple runs per hour.
        """
        story.append(Paragraph(optimization_content, self.body_style))
        
        return story
    
    def _create_pipeline_section(self) -> List:
        """Create pipeline section."""
        story = []
        story.append(Paragraph("4. Data Collection Pipeline", self.section_style))
        
        story.append(Paragraph("4.1 Complete Data Flow", self.subsection_style))
        
        flow = """
        <b>User Input (interactive mode)</b><br/>
        ↓<br/>
        <b>[1] Determine Collection Parameters</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Topics: ["topic:cybersecurity", custom topics...]<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Keywords: ["EDR bypass", custom keywords...]<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;└─ Timeframe: 1/7/30 days → date_threshold<br/>
        ↓<br/>
        <b>[2] Phase 1: Topic-based Search (REST API)</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;For each topic:<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;├─ Build query with date filter<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;├─ REST API search (up to 100 repos)<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;├─ Fetch extended data (if not throttling)<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;└─ Classify & score<br/>
        ↓<br/>
        <b>[3] Phase 2: Keyword-based Search (REST API)</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;Repeat Phase 1 for each keyword<br/>
        ↓<br/>
        <b>[4] Phase 3: Deduplication</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;Remove repos with same (owner + name)<br/>
        ↓<br/>
        <b>[5] Phase 4: Intelligence Calculation</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Star velocity metrics<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Activity scoring<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Risk/trend detection<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;└─ Fork-to-star analysis<br/>
        ↓<br/>
        <b>[6] Phase 5: JSON Export</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;Save with metadata & statistics<br/>
        ↓<br/>
        <b>Output: github_security_intelligence.json</b><br/>
        """
        story.append(Paragraph(flow, self.code_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("4.2 Per-Repository Processing", self.subsection_style))
        
        per_repo = """
        <b>For each discovered repository:</b><br/>
        <br/>
        1. <b>Validation</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Must have description<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;└─ Must meet star threshold (10+) or be new (created < 30 days)<br/>
        <br/>
        2. <b>Data Enrichment (if not throttling)</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Fetch languages → primary language<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Fetch contributors → contributor count<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;└─ Fetch releases → release count<br/>
        <br/>
        3. <b>Metrics Calculation</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Days since creation<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Days since last commit<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Weekly star growth percentage<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;└─ Fork-to-star ratio<br/>
        <br/>
        4. <b>Intelligence Classification</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Category detection (6 categories)<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Risk assessment (binary flag)<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Trend analysis (multi-signal detection)<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─ Activity scoring (High/Medium/Low)<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;└─ Star velocity categorization<br/>
        <br/>
        5. <b>Export with enriched metadata</b><br/>
        &nbsp;&nbsp;&nbsp;&nbsp;All signals included in JSON output
        """
        story.append(Paragraph(per_repo, self.body_style))
        
        return story
    
    def _create_architecture_section(self) -> List:
        """Create architecture section."""
        story = []
        story.append(Paragraph("5. Project Architecture", self.section_style))
        
        story.append(Paragraph("5.1 Module Structure", self.subsection_style))
        
        modules = """
        <b>github_client.py</b> - GitHub REST API Wrapper<br/>
        &nbsp;&nbsp;├─ Rate limit tracking & throttling<br/>
        &nbsp;&nbsp;├─ search_repositories(query) - Main search method<br/>
        &nbsp;&nbsp;├─ get_repository_languages() - Language data<br/>
        &nbsp;&nbsp;├─ get_contributors() - Contributor count<br/>
        &nbsp;&nbsp;├─ get_releases() - Release information<br/>
        &nbsp;&nbsp;└─ should_throttle() - Quota decision<br/>
        <br/>
        <b>graphql_client.py</b> - GraphQL Batch API<br/>
        &nbsp;&nbsp;├─ batch_fetch_repositories() - Batch 10 repos<br/>
        &nbsp;&nbsp;├─ fetch_star_timeline() - Growth estimation<br/>
        &nbsp;&nbsp;├─ fetch_security_advisories() - CVE data<br/>
        &nbsp;&nbsp;└─ Rate limit point tracking<br/>
        <br/>
        <b>classifier.py</b> - Intelligence Analysis<br/>
        &nbsp;&nbsp;├─ classify_repository() → (category, risk_flag)<br/>
        &nbsp;&nbsp;├─ is_trending() → multi-signal analysis<br/>
        &nbsp;&nbsp;├─ calculate_activity_score() → High/Medium/Low<br/>
        &nbsp;&nbsp;├─ calculate_star_velocity() → metrics<br/>
        &nbsp;&nbsp;├─ calculate_fork_to_star_ratio() → adoption indicator<br/>
        &nbsp;&nbsp;└─ assess_advisory_severity() → CVE assessment<br/>
        <br/>
        <b>collector.py</b> - Orchestration Engine<br/>
        &nbsp;&nbsp;├─ collect_from_topics() - Topic-based search + time filter<br/>
        &nbsp;&nbsp;├─ collect_from_keywords() - Keyword search + time filter<br/>
        &nbsp;&nbsp;├─ collect_all() - Execute full pipeline<br/>
        &nbsp;&nbsp;├─ _process_repository() - Single repo enrichment<br/>
        &nbsp;&nbsp;├─ export_json() - Save results<br/>
        &nbsp;&nbsp;└─ get_summary_stats() - Generate statistics<br/>
        <br/>
        <b>interactive.py</b> - User Input Handling<br/>
        &nbsp;&nbsp;├─ get_user_topics() - Menu: custom topics<br/>
        &nbsp;&nbsp;├─ get_user_keywords() - Menu: custom keywords<br/>
        &nbsp;&nbsp;├─ get_user_timeframe() - Select 1/7/30 days<br/>
        &nbsp;&nbsp;├─ get_collection_mode() - default/custom/hybrid<br/>
        &nbsp;&nbsp;├─ build_search_query() - Add date filter<br/>
        &nbsp;&nbsp;└─ display_summary() - Preview collection<br/>
        <br/>
        <b>pdf_generator.py</b> - Report Generation<br/>
        &nbsp;&nbsp;├─ GitSecPDFGenerator class<br/>
        &nbsp;&nbsp;├─ generate_pdf_report() - JSON to PDF<br/>
        &nbsp;&nbsp;└─ Professional formatting with ReportLab<br/>
        """
        story.append(Paragraph(modules, self.code_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("5.2 Component Relationships", self.subsection_style))
        
        relationships = """
        <b>Execution Flow:</b><br/>
        <br/>
        main.py (CLI entry)↓<br/>
        ├─→ InteractiveCollector (user input) ↓↓<br/>
        ├─→ SecurityRepositoryCollector (orchestrator) ↓<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─→ GitHubClient (REST API calls) ↓<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;│&nbsp;&nbsp;&nbsp;&nbsp;└─→ GitHub REST API<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;├─→ RepositoryClassifier (intelligence) ↓<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;│&nbsp;&nbsp;&nbsp;&nbsp;└─→ Analysis algorithms<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;└─→ export_json() ↓<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;└─→ output/github_security_intelligence.json<br/>
        └─→ [Optional] PDFGenerator ↓<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;└─→ github_security_intelligence.pdf<br/>
        """
        story.append(Paragraph(relationships, self.code_style))
        
        return story
    
    def _create_classification_section(self) -> List:
        """Create classification section."""
        story = []
        story.append(Paragraph("6. Classification System", self.section_style))
        
        story.append(Paragraph("6.1 Six Repository Categories", self.subsection_style))
        
        categories = """
        <b>Defensive_Tool</b><br/>
        Security tools for defense, detection, monitoring<br/>
        Examples: YARA rules, IDS signatures, endpoint detection tools<br/>
        Keywords: detection, defense, monitoring, edr, firewall, waf<br/>
        Risk: Generally Low<br/>
        <br/>
        <b>Offensive_Research</b><br/>
        Research on attack techniques and exploitation methods<br/>
        Examples: New exploitation methods, security research papers<br/>
        Keywords: exploit, bypass, rce, payload, attack<br/>
        Risk: Potentially High (context-dependent)<br/>
        <br/>
        <b>Research_PoC</b><br/>
        Proof-of-concept implementations for research<br/>
        Examples: CVE PoCs, vulnerability demonstrations<br/>
        Keywords: proof of concept, poc, demonstration<br/>
        Risk: High (executable exploits)<br/>
        <br/>
        <b>Threat_Intelligence_Tool</b><br/>
        Tools for collecting and analyzing threat data<br/>
        Examples: IOC repositories, malware analysis tools<br/>
        Keywords: threat, ioc, malware, forensics, analysis<br/>
        Risk: Low (defensive)<br/>
        <br/>
        <b>Security_Framework</b><br/>
        Security testing and orchestration platforms<br/>
        Examples: Penetration testing frameworks, security platforms<br/>
        Keywords: framework, platform, orchestration, engine<br/>
        Risk: Medium (depends on use case)<br/>
        <br/>
        <b>Unknown</b><br/>
        Uncategorized security repositories<br/>
        Cannot be confidently classified into above categories
        """
        story.append(Paragraph(categories, self.body_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("6.2 Risk Assessment Details", self.subsection_style))
        
        risk_detail = """
        <b>Risk Flag Triggering Keywords:</b><br/>
        • "exploit" - Direct exploitation code<br/>
        • "rce" / "remote code execution" - Critical impact<br/>
        • "bypass" - Evasion techniques<br/>
        • "zero day" / "0day" - Unpatched vulnerabilities<br/>
        • "payload" - Attack delivery mechanism<br/>
        • "shellcode" - Low-level exploitation code<br/>
        • "poc" / "proof of concept" - Functional exploits<br/>
        <br/>
        <b>Risk Context:</b><br/>
        High-risk flag indicates research PoCs or exploit code. These are collected for <b>intelligence 
        purposes only</b> to understand emerging threats and research directions—not for offensive use.
        <br/>
        <br/>
        <b>Dual-Flag System:</b><br/>
        • risk_flag: Boolean - indicates dangerous/exploit content<br/>
        • trend_flag: Boolean - indicates emerging/high-velocity repos<br/>
        <br/>
        Both flags allow filtering and analysis in output JSON.
        """
        story.append(Paragraph(risk_detail, self.body_style))
        
        return story
    
    def _create_output_section(self) -> List:
        """Create output and analytics section."""
        story = []
        story.append(Paragraph("7. Output Format & Analytics", self.section_style))
        
        story.append(Paragraph("7.1 JSON Output Structure", self.subsection_style))
        
        json_content = """
        <font face="Courier" size="8">{<br/>
        &nbsp;&nbsp;"source": "github",<br/>
        &nbsp;&nbsp;"collection_date": "2026-03-10",<br/>
        &nbsp;&nbsp;"collection_time": "2026-03-10T14:30:00",<br/>
        &nbsp;&nbsp;"rate_limit": {<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;"remaining": 4200,<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;"authenticated": true,<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;"requests_made": 312<br/>
        &nbsp;&nbsp;},<br/>
        &nbsp;&nbsp;"total_repositories": 150,<br/>
        &nbsp;&nbsp;"repositories": [<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;{<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"repository_name": "edr-bypass-poc",<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"owner_name": "security-researcher",<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"stars": 450,<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"forks_count": 85,<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"category": "Research_PoC",<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"risk_flag": true,<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"trend_flag": true,<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"activity_score": "High",<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"weekly_star_growth": 35.5,<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"fork_to_star_ratio": 0.189<br/>
        &nbsp;&nbsp;&nbsp;&nbsp;}<br/>
        &nbsp;&nbsp;]<br/>
        }</font><br/>
        """
        story.append(Paragraph(json_content, self.code_style))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("7.2 Intelligence Signals Exported", self.subsection_style))
        
        signals = """
        <b>Basic Repository Information:</b><br/>
        • repository_name, owner_name, description<br/>
        • owner_type (User/Organization)<br/>
        • created_date, last_updated_date<br/>
        • primary_language, license_type<br/>
        <br/>
        <b>Engagement Metrics:</b><br/>
        • stars, forks_count, watchers_count, open_issues_count<br/>
        • topics (tags/keywords)<br/>
        • repository_url (GitHub link)<br/>
        <br/>
        <b>Activity Metrics:</b><br/>
        • days_since_last_commit<br/>
        • number_of_releases<br/>
        • contributor_count<br/>
        • activity_score (High/Medium/Low) - 4-component weighted<br/>
        <br/>
        <b>Advanced Intelligence Signals:</b><br/>
        • <b>category:</b> 6-category classification system<br/>
        • <b>risk_flag:</b> Boolean - high-risk keywords detected<br/>
        • <b>trend_flag:</b> Boolean - multi-signal trend detection<br/>
        • <b>weekly_star_growth:</b> Percentage growth per week<br/>
        • <b>fork_to_star_ratio:</b> Adoption & maintenance indicator<br/>
        • <b>weekly_growth_estimate:</b> Display-friendly growth with emoji (📈)<br/>
        • <b>velocity_category:</b> Rapid/Fast/Moderate/Stable<br/>
        <br/>
        <b>Summary Statistics (per collection):</b><br/>
        • total_repositories<br/>
        • high_risk_count<br/>
        • trending_count<br/>
        • average_stars<br/>
        • category_distribution<br/>
        • primary_languages_distribution<br/>
        <br/>
        <b>Rate Limit Metadata:</b><br/>
        • remaining: API quota remaining<br/>
        • authenticated: Whether token used<br/>
        • requests_made: Total API calls during collection
        """
        story.append(Paragraph(signals, self.body_style))
        
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph("Document Version Information", self.subsection_style))
        
        version_info = """
        <b>Project Version:</b> 2.1<br/>
        <b>Date Generated:</b> March 10, 2026<br/>
        <br/>
        <b>Key Features Implemented:</b><br/>
        ✓ GraphQL batch queries<br/>
        ✓ Intelligent rate limit management<br/>
        ✓ Star velocity analysis<br/>
        ✓ Weighted activity scoring<br/>
        ✓ Multi-signal trend detection<br/>
        ✓ Interactive user input<br/>
        ✓ Time-based filtering (1/7/30 days)<br/>
        ✓ Professional PDF reporting<br/>
        <br/>
        For more information, visit the project repository or consult the README documentation.
        """
        story.append(Paragraph(version_info, self.body_style))
        
        return story


def generate_technical_documentation_pdf(output_file: str = "github_security_intelligence_technical.pdf") -> str:
    """
    Generate comprehensive technical documentation PDF.
    
    Args:
        output_file: Output PDF path
        
    Returns:
        Path to generated PDF
    """
    generator = TechnicalDocumentationPDF(output_file)
    generator.generate()
    return output_file


if __name__ == "__main__":
    try:
        pdf_path = generate_technical_documentation_pdf()
        print(f"✓ Technical documentation PDF created: {pdf_path}")
    except Exception as e:
        print(f"✗ Error generating documentation PDF: {e}")
        import traceback
        traceback.print_exc()
