"""
Main entry point for GitHub Security Intelligence Data Collector.
"""
import sys
import os
import argparse
from pathlib import Path

# Import from src package
from src.collector import SecurityRepositoryCollector
from src.interactive import InteractiveCollector


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="GitHub Security Intelligence Data Collector",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                           # Run with default settings
  python main.py --interactive             # Interactive mode (custom topics/keywords/timeframe)
  python main.py --output ./custom_output.json    # Custom output file
  python main.py --token YOUR_GITHUB_TOKEN       # Use GitHub token for higher rate limits
  python main.py --stats                  # Show summary statistics
  python main.py --pdf                    # Generate PDF report
        """
    )
    
    parser.add_argument(
        "-i", "--interactive",
        action="store_true",
        help="Enable interactive mode to customize topics, keywords, and timeframe"
    )
    
    parser.add_argument(
        "-o", "--output",
        default="output/github_security_intelligence.json",
        help="Output JSON file path (default: output/github_security_intelligence.json)"
    )
    
    parser.add_argument(
        "-t", "--token",
        help="GitHub personal access token (or set GITHUB_TOKEN env var)"
    )
    
    parser.add_argument(
        "-s", "--stats",
        action="store_true",
        help="Print summary statistics after collection"
    )
    
    parser.add_argument(
        "--risk-only",
        action="store_true",
        help="Include only high-risk repositories in output"
    )
    
    parser.add_argument(
        "--trending-only",
        action="store_true",
        help="Include only trending repositories in output"
    )
    
    parser.add_argument(
        "--pdf",
        action="store_true",
        help="Generate PDF report from results"
    )
    
    args = parser.parse_args()
    
    # Ensure output directory exists
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("GitHub Security Intelligence Data Collector")
    print("=" * 60)
    print()
    
    # Get GitHub token
    token = args.token or os.getenv("GITHUB_TOKEN")
    
    # Initialize parameters
    topics = None
    keywords = None
    timeframe_days = 7
    
    # Interactive mode
    if args.interactive:
        print("Starting Interactive Collection Mode\n")
        
        # Get user preferences
        mode = InteractiveCollector.get_collection_mode()
        
        if mode in ["custom", "hybrid"]:
            topics = InteractiveCollector.get_user_topics()
            keywords = InteractiveCollector.get_user_keywords()
        
        timeframe_days, timeframe_label = InteractiveCollector.get_user_timeframe()
        
        # Show collection summary
        print()
        InteractiveCollector.display_summary(
            topics or SecurityRepositoryCollector.DEFAULT_SECURITY_TOPICS,
            keywords or SecurityRepositoryCollector.DEFAULT_SECURITY_KEYWORDS,
            timeframe_label
        )
        
        # Confirm before starting
        print("\n")
        confirm = input("Proceed with collection? (yes/no): ").strip().lower()
        if confirm not in ["yes", "y"]:
            print("Collection cancelled.")
            sys.exit(0)
        print()
    
    # Initialize collector with parameters
    collector = SecurityRepositoryCollector(
        token=token,
        topics=topics,
        keywords=keywords,
        timeframe_days=timeframe_days
    )
    
    # Perform collection
    try:
        repositories = collector.collect_all()
        print(f"\nTotal repositories collected: {len(repositories)}")
        
        # Filter if requested
        if args.risk_only:
            repositories = [r for r in repositories if r.get("risk_flag")]
            print(f"After risk filter: {len(repositories)}")
        
        if args.trending_only:
            repositories = [r for r in repositories if r.get("trend_flag")]
            print(f"After trend filter: {len(repositories)}")
        
        collector.repositories = repositories
        
        # Export
        collector.export_json(str(output_path))
        
        # Statistics
        if args.stats:
            print("\n" + "=" * 60)
            print("SUMMARY STATISTICS")
            print("=" * 60)
            stats = collector.get_summary_stats()
            
            print(f"\nTotal Repositories: {stats.get('total_repositories', 0)}")
            print(f"High-Risk Count: {stats.get('high_risk_count', 0)}")
            print(f"Trending Count: {stats.get('trending_count', 0)}")
            print(f"Average Stars: {stats.get('average_stars', 0)}")
            
            print("\nBy Category:")
            for category, count in stats.get('categories', {}).items():
                print(f"  {category}: {count}")
            
            print("\nTop Languages:")
            languages = sorted(stats.get('primary_languages', {}).items(), 
                             key=lambda x: x[1], reverse=True)[:10]
            for lang, count in languages:
                print(f"  {lang}: {count}")
        
        print("\n" + "=" * 60)
        print("✓ Collection completed successfully")
        print(f"✓ Results saved to: {output_path}")
        print("=" * 60)
        
        # Generate PDF if requested
        if args.pdf:
            print("\n" + "=" * 60)
            print("Generating PDF Report...")
            print("=" * 60)
            try:
                from src.pdf_generator import generate_pdf_report
                pdf_output = str(output_path.parent / "github_security_intelligence.pdf")
                generate_pdf_report(str(output_path), pdf_output)
                print(f"✓ PDF Report saved to: {pdf_output}")
            except ImportError:
                print("✗ reportlab not installed. Install with: pip install reportlab")
            except Exception as e:
                print(f"✗ Error generating PDF: {e}")
        
    except KeyboardInterrupt:
        print("\n⚠ Collection interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error during collection: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

