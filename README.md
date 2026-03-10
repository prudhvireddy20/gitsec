# GitHub Security Intelligence Data Collector

**Version 2.0** - Advanced Metadata Collection with Star Velocity Analysis, Activity Scoring, and Rate Limit Management

A Python-based agent for collecting structured metadata about cybersecurity-related repositories from GitHub with intelligent API optimization.

## Overview

This tool monitors GitHub for cybersecurity repositories and extracts only high-level metadata and intelligence signals. It focuses on **research and intelligence** only—**not offensive capabilities**.

**Advanced Features:**
- GraphQL batch queries to reduce API calls
- Star velocity and weekly growth analysis
- Fork-to-star ratio analysis for maintenance signals
- Activity scoring (High/Medium/Low)
- Intelligent rate limit management
- Automatic throttling to prevent API blocking
- Security advisory detection
- Real-time rate limit tracking

**Key Principles:**
- ✓ Collect metadata only
- ✓ Do NOT clone repositories  
- ✓ Do NOT execute code
- ✓ Do NOT extract exploit payloads
- ✓ Do NOT summarize exploit code logic
- ✓ Focus on intelligence signals

## Features

### Data Collection
- Searches by **8 security topics** (cybersecurity, red-team, blue-team, threat-intelligence, cloud-security, ai-security, vulnerability-scanner, malware-analysis)
- Searches by **6+ security keywords** (EDR bypass, container escape, zero day, LLM security, supply chain attack, detection engineering)
- Collects comprehensive metadata for each repository

### Advanced Analytics & Intelligence Signals
- **Star Velocity Analysis**: Weekly/monthly growth rates and velocity categorization (Rapid/Fast/Moderate/Stable)
- **Activity Scoring**: Comprehensive scoring (High/Medium/Low) based on:
  - Commit recency (35% weight)
  - Contributor count (30% weight)
  - Release frequency (20% weight)
  - Star momentum (15% weight)
- **Fork-to-Star Ratio**: Identifies maintenance and adoption patterns
- **Trend Detection**: Multi-signal detection using:
  - New repositories with strong growth
  - High weekly star growth (>15%)
  - Emerging security keywords
  - Fork spike indicators
- **Security Advisory Detection**: Links to GitHub security advisories (when authenticated)

### API Optimization
- **GraphQL Batch Queries**: Fetch multiple repositories' nested data in single query
- **Intelligent Rate Limiting**: 
  - Automatic throttling when <10% limit remaining
  - Reduced API calls when approaching limits
  - Rate limit status tracking and reporting
- **REST vs GraphQL Strategy**: Uses each API optimally for different query types

### Extracted Metadata

For each repository:

**Basic Information:**
- Repository name and owner
- Owner type (user/organization)
- Description
- Primary programming language
- Creation and last update dates
- Stars, forks, watchers, open issues counts
- Topics/tags
- License type

**Activity Metrics:**
- Days since last commit
- Number of releases
- Contributor count
- Activity score (High/Medium/Low)

**Advanced Intelligence:**
- **Category**: Defensive_Tool, Offensive_Research, Research_PoC, Threat_Intelligence_Tool, Security_Framework, Unknown
- **Risk Flag**: High-risk marker for research PoCs and exploits
- **Trend Flag**: Emerging and high-velocity repositories
- **Weekly Star Growth**: Percentage growth per week
- **Fork-to-Star Ratio**: Ratio indicating community engagement and maintenance
- **Velocity Category**: Growth speed classification (Rapid/Fast/Moderate/Stable)
- **Weekly Growth Estimate**: Display-friendly growth indicator with activity status

## Installation

### Requirements
- Python 3.8+
- `requests` library
- `python-dotenv` for token management

### Quick Start (Recommended)

Run the quick start script to automatically set up the virtual environment:

```bash
cd /home/prudhvi/Documents/gitsec-agent
bash quickstart.sh
```

This script will:
- Create a virtual environment if needed
- Activate the virtual environment
- Install all dependencies

### Manual Setup

1. Navigate to project directory:
```bash
cd /home/prudhvi/Documents/gitsec-agent
```

2. Create and activate virtual environment:
```bash
# Create venv
python3 -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

3. Install dependencies in virtual environment:
```bash
pip install -r requirements.txt
```

### Virtual Environment Management

Set up GitHub token (optional, for higher API rate limits):
```bash
export GITHUB_TOKEN=your_github_token_here
```

Or create a `.env` file in project root:
```
GITHUB_TOKEN=your_github_token_here
```

Deactivate virtual environment when finished:
```bash
deactivate
```

### Verify Installation

Test that all modules are properly installed:
```bash
python3 -c "from src import GitHubClient, RepositoryClassifier, SecurityRepositoryCollector; print('✓ Setup complete!')"
```

## Usage

### Basic Collection
```bash
python main.py
```

Outputs to `output/github_security_intelligence.json` by default.

### Custom Output Path
```bash
python main.py -o ./my_output.json
```

### With GitHub Token
```bash
python main.py --token YOUR_TOKEN
```

### Include Summary Statistics
```bash
python main.py --stats
```

### Filter Options
```bash
# High-risk repositories only
python main.py --risk-only

# Trending repositories only
python main.py --trending-only
```

### Generate PDF Report
```bash
# Generate PDF from collected data
python main.py --pdf

# Complete workflow: collect + generate PDF + show stats
python main.py --token your_github_token --stats --pdf
```

### Standalone PDF Generation
Generate PDF from existing JSON data without re-collecting:
```bash
# Using standalone script
python pdf_report.py output/github_security_intelligence.json

# Or specify custom output PDF path
python pdf_report.py output/github_security_intelligence.json reports/security_report.pdf

# Using Python directly
python -c "from src.pdf_generator import generate_pdf_report; generate_pdf_report('output/github_security_intelligence.json')"
```

### Generate Technical Documentation PDF
Generate comprehensive technical documentation with detailed walk-through of how the project works:
```bash
# Generate technical documentation (18-page PDF)
python generate_documentation.py

# Or using Python directly
python src/documentation_pdf.py
```

**Technical Documentation Includes:**
- Data Fetching Architecture (REST v3 + GraphQL v4)
- Intelligence Analysis Techniques (star velocity, activity scoring, fork-to-star ratio)
- Rate Limit Management & Throttling Strategy
- Complete Data Collection Pipeline
- Project Architecture & Module Documentation
- Classification System (6 categories)
- Output Format & Intelligence Signals

### Complete Example
```bash
python main.py \
  --token your_github_token \
  --output ./intelligence_report.json \
  --stats \
  --pdf
```

## Output Format

JSON output structure:

```json
{
  "source": "github",
  "collection_date": "2025-03-04",
  "collection_time": "2025-03-04T14:30:00.000000",
  "rate_limit": {
    "remaining": 4200,
    "authenticated": true,
    "requests_made": 312
  },
  "total_repositories": 150,
  "repositories": [
    {
      "repository_name": "example-tool",
      "owner_name": "security-org",
      "owner_type": "Organization",
      "description": "Tool for security analysis...",
      "primary_language": "Python",
      "created_date": "2024-12-01",
      "last_updated_date": "2025-03-02",
      "stars": 2500,
      "forks_count": 450,
      "watchers_count": 1200,
      "open_issues_count": 23,
      "topics": ["security", "tool", "detection"],
      "license_type": "MIT",
      "days_since_last_commit": 2,
      "number_of_releases": 15,
      "contributor_count": 28,
      "category": "Defensive_Tool",
      "activity_score": "High",
      "risk_flag": false,
      "trend_flag": true,
      "weekly_star_growth": 8.5,
      "fork_to_star_ratio": 0.18,
      "weekly_growth_estimate": "8.5% 📈",
      "repository_url": "https://github.com/security-org/example-tool"
    }
  ]
}
```

## Classification Categories

| Category | Description | Example |
|----------|-------------|---------|
| **Defensive_Tool** | Security tools for defense, detection, monitoring | YARA rules, IDS signatures, endpoint detection |
| **Offensive_Research** | Research on attack techniques and methods | New exploitation methods, security research |
| **Research_PoC** | Proof-of-concept exploits for research | CVE PoCs, vulnerability demonstrations |
| **Threat_Intelligence_Tool** | Tools for collecting and analyzing threat data | IOC repositories, malware analysis tools |
| **Security_Framework** | Security frameworks and platforms | Testing frameworks, orchestration systems |
| **Unknown** | Uncategorized security repositories | Generic security projects |

## Risk Assessment

**High Risk Flag** is set when repository contains:
- "exploit"
- "RCE" (Remote Code Execution)
- "bypass"
- "zero day" / "0day"
- "payload"
- "shellcode"

⚠️ **Important**: High-risk flag indicates research PoCs or exploit code. These are collected for **intelligence purposes only** to understand emerging threats and research directions—not for offensive use.

## Trend Detection

**Trend Flag** is set when:
- Repository created within last 30 days AND has > 100 stars
- Contains emerging keywords: LLM security, AI security, supply chain, container escape
- High growth in forks or engagement

## Project Structure

```
gitsec-agent/
├── venv/                               # Virtual environment (created by setup)
│   ├── bin/                            # Python executables
│   ├── lib/                            # Installed packages
│   └── include/                        # C headers
├── main.py                             # Main entry point
├── pdf_report.py                       # Standalone PDF report generation
├── generate_documentation.py           # Generate technical documentation PDF
├── quickstart.sh                       # Quick setup script
├── requirements.txt                    # Python dependencies
├── README.md                           # This file
├── .env.example                        # Example environment variables
├── .gitignore                          # Git ignore rules
├── src/                                # Application source code
│   ├── __init__.py                     # Package initialization
│   ├── github_client.py                # GitHub API wrapper
│   ├── classifier.py                   # Classification logic
│   ├── collector.py                    # Main collection logic
│   ├── interactive.py                  # User input handling
│   ├── pdf_generator.py                # PDF report generation
│   └── documentation_pdf.py            # Technical documentation PDF
├── output/                             # Output directory (created at runtime)
│   ├── github_security_intelligence.json         # Collection results (JSON)
│   ├── github_security_intelligence.pdf          # Collection report (PDF)
│   └── github_security_intelligence_technical.pdf # Technical documentation (PDF)
└── .github/
    └── copilot-instructions.md         # GitHub Copilot instructions
```

**Note:** The `venv/` directory is automatically created during setup and contains all isolated Python packages. It's excluded from version control via `.gitignore`.

## Module Documentation

### `github_client.py`
Wrapper around GitHub REST API v3:
- `search_repositories()` - Search by query terms
- `get_repository()` - Get detailed repo info
- `get_contributors()` - Get contributor count
- `get_releases()` - Get release information
- `extract_primary_language()` - Identify main programming language

### `classifier.py`
Classification and analysis:
- `classify_repository()` - Categorize repository
- `is_trending()` - Detect trending repos
- `calculate_activity_score()` - Measure repo activity
- `estimate_weekly_growth()` - Estimate growth rate

### `collector.py`
Main collection orchestration:
- `collect_from_topics()` - Search by security topics
- `collect_from_keywords()` - Search by keywords
- `collect_all()` - Perform complete collection
- `export_json()` - Save results to JSON
- `get_summary_stats()` - Generate statistics

### `interactive.py`
User interaction and parameterization:
- `get_user_topics()` - Get custom topics from user
- `get_user_keywords()` - Get custom keywords from user
- `get_user_timeframe()` - Select time-based filtering (1/7/30 days)
- `get_collection_mode()` - Choose default/custom/hybrid mode
- `build_search_query()` - Build search queries with date filtering
- `display_summary()` - Preview collection before starting

### `pdf_generator.py`
Professional PDF report generation:
- `GitSecPDFGenerator` - Main PDF generation class
- `generate_pdf_report()` - Convert JSON to PDF
- Features: Collection metadata, summary statistics, repository table, detailed listings

### `documentation_pdf.py`
Technical documentation PDF generation:
- `TechnicalDocumentationPDF` - Documentation generator class
- `generate_technical_documentation_pdf()` - Create 18-page technical guide
- Contents: API architecture, intelligence techniques, rate limiting, data flow, classification system

## Rate Limits

Without GitHub token: 60 requests/hour
With GitHub token: 5,000 requests/hour

The collector is rate-limit aware and will pause if approaching limits.

## Configuration

Environment variables:
- `GITHUB_TOKEN` - GitHub personal access token

Create `.env` file for easy configuration:
```
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

## Legal & Ethics

This tool is designed for **security intelligence and research only**.

**Acceptable Uses:**
- Security research and threat analysis
- Infrastructure security monitoring
- Vulnerability trend analysis
- Academic cybersecurity research
- Compliance and risk assessment

**Prohibited Uses:**
- Extracting exploit code for offensive purposes
- Creating weaponized versions of tools
- Unauthorized access or malicious activity
- Violating GitHub's Terms of Service
- Any illegal or unethical activity

## Troubleshooting

### API Rate Limit Exceeded
Solution: Use a GitHub token with `--token` flag or set `GITHUB_TOKEN` environment variable.

### Empty Results
- Check your search keywords
- Verify internet connection
- Ensure GitHub API is accessible

### Import Errors
```bash
pip install -r requirements.txt
python -m pip install --upgrade pip
```

## Contributing

This is a research tool. For improvements or issues:
1. Test thoroughly
2. Maintain data integrity
3. Follow ethical guidelines
4. Document changes

## License

MIT License - See LICENSE file for details

## Disclaimer

This tool collects publicly available information from GitHub. Users are responsible for:
- Complying with GitHub's Terms of Service
- Using collected data ethically and legally
- Respecting researchers' intellectual property
- Following local laws and regulations

Data collected represents snapshots and may not reflect current state of repositories.

## Support

For issues or questions:
- Check README.md for common solutions
- Review GitHub API documentation
- Ensure Python 3.8+ is installed
- Verify API token validity

---

**Last Updated:** 2025-03-03  
**Version:** 1.0.0
