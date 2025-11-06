"""Example of using LangChain agents to analyze transcripts."""

import os
from pathlib import Path

from dotenv import load_dotenv

from src.agents import TranscriptAnalysisAgent
from src.markdown_formatter import MarkdownFormatter
from src.parser import TranscriptParser

# Load environment variables from .env file
load_dotenv()


def main() -> None:
    """Demonstrate transcript analysis with LangChain agents."""
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Error: OPENAI_API_KEY not found in environment variables")
        print("Please create a .env file with your OpenAI API key")
        print("See .env.example for reference")
        return

    # Parse a transcript
    transcript_file = Path("data/transcripts/AT_BAWG.VI_2025-10-22T08-00-00.csv")

    if not transcript_file.exists():
        print(f"File not found: {transcript_file}")
        return

    print("=" * 80)
    print("🤖 Transcript Analysis Agent")
    print("=" * 80)
    print(f"\n📄 Parsing transcript: {transcript_file.name}")

    event = TranscriptParser.parse_csv(transcript_file)

    print(f"✅ Parsed successfully")
    print(f"   Company: {event.metadata.ric}")
    print(f"   Date: {event.metadata.end_time.strftime('%Y-%m-%d')}")
    print(f"   Sections: {len(event.sections)}")
    print(f"   Speakers: {len(event.all_speakers)}")

    # Initialize the agent
    print("\n" + "=" * 80)
    print("🔧 Initializing LangChain Agent")
    print("=" * 80)

    agent = TranscriptAnalysisAgent()
    print("✅ Agent initialized with GPT-4o-mini")

    # Run analysis
    print("\n" + "=" * 80)
    print("🧠 Analyzing Transcript...")
    print("=" * 80)
    print("\nThis may take 30-60 seconds as the agent:")
    print("  1. Generates catchy title")
    print("  2. Creates executive summary")
    print("  3. Extracts key points")
    print("  4. Identifies keywords and topics")
    print()

    processed_event = agent.analyze(event)

    # Display results
    print("\n" + "=" * 80)
    print("📊 Analysis Results")
    print("=" * 80)

    if processed_event.headings:
        print(f"\n📌 Catchy Title:")
        print(f"   {processed_event.headings.main_heading}")

    if processed_event.summary:
        print(f"\n📝 Executive Summary:")
        print(f"   {processed_event.summary.summary_text[:200]}...")
        print(f"   (Full length: {len(processed_event.summary.summary_text)} characters)")

    if processed_event.summary and processed_event.summary.key_points:
        print(f"\n🎯 Key Points ({len(processed_event.summary.key_points)}):")
        for i, point in enumerate(processed_event.summary.key_points, 1):
            print(f"   {i}. {point}")

    if processed_event.keywords:
        if processed_event.keywords.keywords:
            print(f"\n🔑 Keywords:")
            print(f"   {', '.join(processed_event.keywords.keywords)}")

        if processed_event.keywords.topics:
            print(f"\n📚 Topics:")
            for topic in processed_event.keywords.topics:
                print(f"   • {topic}")

    # Save to markdown
    print("\n" + "=" * 80)
    print("💾 Saving Results")
    print("=" * 80)

    output_dir = Path("output/agent_analysis")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save full analysis
    markdown_output = MarkdownFormatter.format_processed_event(
        processed_event, include_metadata=True, include_analysis=True
    )

    output_file = output_dir / f"{event.metadata.ric}_{event.metadata.end_time.strftime('%Y%m%d')}_analysis.md"
    output_file.write_text(markdown_output, encoding="utf-8")

    print(f"✅ Full analysis saved to: {output_file}")
    print(f"   File size: {len(markdown_output):,} characters")

    # Save summary only
    summary_lines = []
    if processed_event.headings:
        summary_lines.append(f"# {processed_event.headings.main_heading}\n")

    if processed_event.summary:
        summary_lines.append("## Executive Summary\n")
        summary_lines.append(processed_event.summary.summary_text)
        summary_lines.append("\n")

        if processed_event.summary.key_points:
            summary_lines.append("## Key Points\n")
            for i, point in enumerate(processed_event.summary.key_points, 1):
                summary_lines.append(f"{i}. {point}")
            summary_lines.append("\n")

    summary_file = output_dir / f"{event.metadata.ric}_{event.metadata.end_time.strftime('%Y%m%d')}_summary.md"
    summary_file.write_text("\n".join(summary_lines), encoding="utf-8")

    print(f"✅ Executive summary saved to: {summary_file}")

    print("\n" + "=" * 80)
    print("✨ Analysis Complete!")
    print("=" * 80)


if __name__ == "__main__":
    main()
