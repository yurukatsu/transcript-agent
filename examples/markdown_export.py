"""Example of exporting transcript to markdown format."""

from pathlib import Path

from src.markdown_formatter import MarkdownFormatter
from src.models import Headings, Keywords, ProcessedEvent, Summary
from src.parser import TranscriptParser


def main() -> None:
    """Demonstrate markdown export functionality."""
    # Parse a transcript
    transcript_file = Path("data/transcripts/AT_BAWG.VI_2025-10-22T08-00-00.csv")

    if not transcript_file.exists():
        print(f"File not found: {transcript_file}")
        return

    print("Parsing transcript...")
    event = TranscriptParser.parse_csv(transcript_file)

    # Example 1: Export basic event to markdown
    print("\n" + "=" * 80)
    print("Example 1: Basic Event to Markdown")
    print("=" * 80)

    markdown_output = MarkdownFormatter.format_event(event, include_metadata=True)

    # Save to file
    output_file = Path("output/transcript_basic.md")
    output_file.parent.mkdir(exist_ok=True)
    output_file.write_text(markdown_output, encoding="utf-8")

    print(f"✅ Saved to: {output_file}")
    print(f"   File size: {len(markdown_output)} characters")

    # Show preview
    print("\nPreview (first 500 characters):")
    print("-" * 80)
    print(markdown_output[:500])
    print("...")

    # Example 2: Export without metadata
    print("\n" + "=" * 80)
    print("Example 2: Event without Metadata")
    print("=" * 80)

    markdown_no_meta = MarkdownFormatter.format_event(event, include_metadata=False)
    output_file_no_meta = Path("output/transcript_no_metadata.md")
    output_file_no_meta.write_text(markdown_no_meta, encoding="utf-8")

    print(f"✅ Saved to: {output_file_no_meta}")
    print(f"   File size: {len(markdown_no_meta)} characters")

    # Example 3: Export processed event with analysis
    print("\n" + "=" * 80)
    print("Example 3: Processed Event with Analysis")
    print("=" * 80)

    # Create a processed event with mock analysis data
    processed = ProcessedEvent(
        event=event,
        summary=Summary(
            summary_text="BAWAG Group announced Q3 2025 results with strong performance metrics.",
            key_points=[
                "Net profit of EUR 219 million",
                "Return on tangible common equity of 28%",
                "Cost to income ratio of 36%",
                "CET1 ratio of 14.1%",
            ],
        ),
        keywords=Keywords(
            keywords=["Q3 results", "profitability", "capital", "risk management", "integration"],
            topics=["Financial Performance", "Capital Management", "Risk Management", "M&A Integration"],
        ),
        headings=Headings(
            main_heading="BAWAG Group Q3 2025 Results Conference Call",
            sub_headings=[
                "Financial Highlights",
                "Business Performance",
                "Capital Development",
                "Integration Progress",
                "Q&A Session",
            ],
        ),
    )

    markdown_processed = MarkdownFormatter.format_processed_event(
        processed, include_metadata=True, include_analysis=True
    )

    output_file_processed = Path("output/transcript_with_analysis.md")
    output_file_processed.write_text(markdown_processed, encoding="utf-8")

    print(f"✅ Saved to: {output_file_processed}")
    print(f"   File size: {len(markdown_processed)} characters")

    # Example 4: Export only a specific section
    print("\n" + "=" * 80)
    print("Example 4: Single Section Export")
    print("=" * 80)

    if event.presentation_section:
        section_markdown = MarkdownFormatter.format_section(event.presentation_section)
        output_file_section = Path("output/transcript_presentation_only.md")
        output_file_section.write_text(section_markdown, encoding="utf-8")

        print(f"✅ Saved presentation section to: {output_file_section}")
        print(f"   File size: {len(section_markdown)} characters")

    if event.qa_section:
        qa_markdown = MarkdownFormatter.format_section(event.qa_section)
        output_file_qa = Path("output/transcript_qa_only.md")
        output_file_qa.write_text(qa_markdown, encoding="utf-8")

        print(f"✅ Saved Q&A section to: {output_file_qa}")
        print(f"   File size: {len(qa_markdown)} characters")

    print("\n" + "=" * 80)
    print("All markdown files exported successfully!")
    print("=" * 80)


if __name__ == "__main__":
    main()
