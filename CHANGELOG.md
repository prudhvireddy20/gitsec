# Changelog

## [2.0.0] - 2025-03-04

### Added - Advanced Intelligence Collection

#### Core Features
- **GraphQL API Support** (`graphql_client.py`)
  - Batch query capability reducing API calls per repository
  - Rate limit tracking from GraphQL response headers
  - Security advisory integration (when authenticated)
  - Star timeline estimation
  - Vulnerability alert fetching

- **Rate Limit Management** (enhanced `github_client.py`)
  - Intelligent throttling when approaching limits
  - Automatic API call reduction based on remaining quota
  - Real-time rate limit status reporting
  - HTTP header-based rate limit tracking
  - Reset time calculation and display

- **Advanced Classification** (enhanced `classifier.py`)
  - Star velocity analysis with 4 categories (Rapid/Fast/Moderate/Stable)
  - Multi-signal trend detection
  - Comprehensive activity scoring (35 weighted metrics)
  - Fork-to-star ratio calculation
  - Security advisory severity assessment
  - Extended keyword detection (attack, adversary, endpoint, etc.)

#### Intelligence Signals
- **Star Velocity Metrics**
  - Weekly growth percentage
  - Monthly growth percentage
  - Daily average stars
  - Velocity categorization

- **Activity Scoring** (Weighted)
  - Commit recency: 35%
  - Contributor count: 30%
  - Release frequency: 20%
  - Star momentum: 15%

- **Trend Detection** (Multi-signal)
  - New repos with >100 stars (≤30 days old)
  - Weekly growth >15%
  - Emerging keywords (LLM, AI, supply chain, container escape)
  - Fork spikes (ratio >0.4)

- **Enhanced Metadata**
  - Watchers count
  - Fork-to-star ratio
  - Weekly star growth
  - Velocity category
  - Weekly growth indicator with emoji

#### API Optimization
- Conditional data fetching based on rate limit status
- REST API for searches, GraphQL for batch enrichment
- Automatic API call reduction when throttling
- Request deduplication via rate limit headers

#### Data Export
- Rate limit metadata in JSON output
- Animated indicators for growth status (📈)
- Per-repository growth estimates
- Activity distribution statistics
- High-risk percentage calculations

### Changed

#### Enhanced Output Format
```json
{
  "rate_limit": {
    "remaining": 4200,
    "authenticated": true,
    "requests_made": 312
  },
  "repositories": [{
    "weekly_star_growth": 8.5,
    "fork_to_star_ratio": 0.18,
    "watchers_count": 1200,
    "weekly_growth_estimate": "8.5% 📈",
    "activity_score": "High"
  }]
}
```

#### Improved Classifier
- Risk detection: "exploit", "rce", "bypass", "zero day", "poc", "proof of concept"
- Category detection: Framework, Offensive_Research indicators
- Advisory assessment with severity levels
- Better handling of edge cases (low-star repos, new repos)

### Performance Improvements
- Intelligent API usage: Skip extended data when throttling
- Batch GraphQL queries for multiple repos
- Reduced REST API calls per repository collection
- Smart conditional requests

### Documentation
- Updated README.md with v2.0 features
- Added rate limit strategy documentation
- Enhanced usage examples with new options
- Comprehensive feature descriptions

### Testing
- All imports verified
- Classifier functions tested with mock data
- Rate limit tracking verified
- JSON export format validated

---

## [1.0.0] - 2025-03-03

### Initial Release
- Basic GitHub API integration
- 8 topic-based searches
- 6+ keyword-based searches
- Simple classification system
- Risk flag detection
- Trend flag detection
- JSON export
- Virtual environment setup
- CLI with options (--stats, --risk-only, --trending-only)

---

### Migration Notes

Existing users should:
1. Update virtual environment: `pip install -r requirements.txt --upgrade`
2. No API changes to main.py invocation
3. Enhanced JSON output includes new fields (backward compatible)
4. Rate limit tracking now automatic

### API Stability
- v2.0 is fully backward compatible with v1.0 JSON output
- All v1.0 filters work with v2.0 collector
- Enhanced statistics now available via --stats option

### Future Roadmap (v3.0)
- [ ] Caching layer for historical data
- [ ] Database backend for trend tracking
- [ ] Visualization dashboard
- [ ] Scheduled collection via cron
- [ ] Slack/Email notifications
- [ ] Commit velocity analysis
- [ ] Contributor influence scoring
- [ ] CVE linking and tracking
