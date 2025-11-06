"""Example usage of the transcript parser and domain models."""

from pathlib import Path

from src.models import ProcessedEvent, SectionType
from src.parser import TranscriptParser


def main() -> None:
    """Demonstrate basic usage of transcript parser."""
    # Parse a single CSV file
    transcript_file = Path("data/transcripts/AT_BAWG.VI_2025-10-22T08-00-00.csv")

    if not transcript_file.exists():
        print(f"File not found: {transcript_file}")
        print("Please ensure the transcript file exists in data/transcripts/")
        return

    # Parse the transcript
    print("=" * 80)
    print("Parsing transcript file...")
    print("=" * 80)
    event = TranscriptParser.parse_csv(transcript_file)

    # Display event metadata
    print("\n📋 Event Metadata:")
    print(f"  Event ID: {event.metadata.event_id}")
    print(f"  Country: {event.metadata.country}")
    print(f"  RIC: {event.metadata.ric}")
    print(f"  End Time: {event.metadata.end_time}")
    print(f"  Last Edited: {event.metadata.date_lastedited}")

    # Display section information
    print(f"\n📚 Sections: {len(event.sections)}")
    for i, section in enumerate(event.sections, 1):
        section_name = "Presentation" if section.section_type == SectionType.PRESENTATION else "Q&A"
        print(f"  {i}. {section_name}: {len(section)} utterances")

    # Display speaker information
    print(f"\n👥 Speakers: {len(event.all_speakers)}")
    for speaker in event.all_speakers[:5]:  # Show first 5 speakers
        role = "Organizer" if speaker.is_organizer else "Participant"
        print(f"  - {speaker.full_name} ({speaker.company_name or 'N/A'}) - {role}")
    if len(event.all_speakers) > 5:
        print(f"  ... and {len(event.all_speakers) - 5} more")

    # Show presentation section summary
    if event.presentation_section:
        print("\n📊 Presentation Section:")
        print(f"  Utterances: {len(event.presentation_section)}")
        print(f"  Speakers: {len(event.presentation_section.speakers)}")
        print(f"  Text length: {len(event.presentation_section.text)} characters")

        # Show first utterance
        if event.presentation_section.utterances:
            first_utterance = event.presentation_section.utterances[0]
            print(f"\n  First utterance:")
            print(f"    Speaker: {first_utterance.speaker.full_name}")
            print(f"    Text preview: {first_utterance.text[:200]}...")

    # Show Q&A section summary
    if event.qa_section:
        print("\n❓ Q&A Section:")
        print(f"  Utterances: {len(event.qa_section)}")
        print(f"  Speakers: {len(event.qa_section.speakers)}")
        print(f"  Text length: {len(event.qa_section.text)} characters")

    # Demonstrate ProcessedEvent wrapper
    print("\n" + "=" * 80)
    print("Creating ProcessedEvent wrapper...")
    print("=" * 80)

    processed_event = ProcessedEvent(
        event=event,
        # These would be filled in by your analysis tasks
        summary=None,
        headings=None,
        keywords=None,
    )

    print(f"\n✅ ProcessedEvent created")
    print(f"  Has analysis: {processed_event.has_analysis}")
    print(f"  Processed at: {processed_event.processed_at}")

    # Example: Parse multiple files
    print("\n" + "=" * 80)
    print("Parsing all transcript files in directory...")
    print("=" * 80)

    transcripts_dir = Path("data/transcripts")
    if transcripts_dir.exists():
        events = TranscriptParser.parse_directory(transcripts_dir)
        print(f"\n✅ Parsed {len(events)} transcript files")

        # Show statistics
        total_sections = sum(len(e.sections) for e in events)
        total_utterances = sum(len(section) for e in events for section in e.sections)
        total_speakers = sum(len(e.all_speakers) for e in events)

        print(f"  Total sections: {total_sections}")
        print(f"  Total utterances: {total_utterances}")
        print(f"  Total speakers: {total_speakers}")

        # Show events by country
        from collections import Counter

        countries = Counter(e.metadata.country for e in events)
        print(f"\n📍 Events by country:")
        for country, count in countries.most_common():
            print(f"  {country}: {count}")


if __name__ == "__main__":
    main()
