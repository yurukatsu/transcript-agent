"""Tests for transcript parser."""

from pathlib import Path

import pytest

from src.models import SectionType
from src.parser import TranscriptParser


class TestTranscriptParser:
    """Test cases for TranscriptParser."""

    @pytest.fixture
    def sample_csv_path(self) -> Path:
        """Get path to a sample CSV file for testing."""
        # Use one of the actual transcript files
        return Path("data/transcripts/AT_BAWG.VI_2025-10-22T08-00-00.csv")

    def test_parse_csv_creates_event(self, sample_csv_path: Path) -> None:
        """Test that parse_csv creates an Event object."""
        if not sample_csv_path.exists():
            pytest.skip(f"Sample file not found: {sample_csv_path}")

        event = TranscriptParser.parse_csv(sample_csv_path)

        assert event is not None
        assert event.metadata is not None
        assert event.metadata.event_id
        assert event.metadata.country
        assert event.metadata.ric

    def test_parse_csv_has_sections(self, sample_csv_path: Path) -> None:
        """Test that parsed event has sections."""
        if not sample_csv_path.exists():
            pytest.skip(f"Sample file not found: {sample_csv_path}")

        event = TranscriptParser.parse_csv(sample_csv_path)

        assert len(event.sections) > 0
        assert event.presentation_section is not None

    def test_parse_csv_has_utterances(self, sample_csv_path: Path) -> None:
        """Test that sections have utterances."""
        if not sample_csv_path.exists():
            pytest.skip(f"Sample file not found: {sample_csv_path}")

        event = TranscriptParser.parse_csv(sample_csv_path)

        for section in event.sections:
            assert len(section.utterances) > 0
            for utterance in section.utterances:
                assert utterance.speaker is not None
                assert utterance.text

    def test_parse_csv_speakers_have_info(self, sample_csv_path: Path) -> None:
        """Test that speakers have information."""
        if not sample_csv_path.exists():
            pytest.skip(f"Sample file not found: {sample_csv_path}")

        event = TranscriptParser.parse_csv(sample_csv_path)

        speakers = event.all_speakers
        assert len(speakers) > 0

        # Check that at least some speakers have detailed info
        identified_speakers = [s for s in speakers if s.is_identified]
        assert len(identified_speakers) > 0

        # Check that at least some speakers have full names
        speakers_with_names = [s for s in identified_speakers if s.first_name and s.last_name]
        assert len(speakers_with_names) > 0

        for speaker in speakers_with_names:
            assert speaker.full_name != speaker.speaker_id
            assert speaker.first_name in speaker.full_name
            assert speaker.last_name in speaker.full_name

    def test_parse_csv_section_ordering(self, sample_csv_path: Path) -> None:
        """Test that sections are ordered correctly (presentation first, then Q&A)."""
        if not sample_csv_path.exists():
            pytest.skip(f"Sample file not found: {sample_csv_path}")

        event = TranscriptParser.parse_csv(sample_csv_path)

        if len(event.sections) >= 2:
            assert event.sections[0].section_type == SectionType.PRESENTATION
            # Find Q&A section if it exists
            qa_sections = [s for s in event.sections if s.section_type == SectionType.QA]
            if qa_sections:
                qa_index = event.sections.index(qa_sections[0])
                presentation_index = 0
                assert presentation_index < qa_index

    def test_parse_nonexistent_file_raises_error(self) -> None:
        """Test that parsing a nonexistent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            TranscriptParser.parse_csv("nonexistent_file.csv")

    def test_event_properties(self, sample_csv_path: Path) -> None:
        """Test Event properties work correctly."""
        if not sample_csv_path.exists():
            pytest.skip(f"Sample file not found: {sample_csv_path}")

        event = TranscriptParser.parse_csv(sample_csv_path)

        # Test full_text property
        full_text = event.full_text
        assert full_text
        assert len(full_text) > 0

        # Test all_speakers property
        speakers = event.all_speakers
        assert len(speakers) > 0

    def test_section_properties(self, sample_csv_path: Path) -> None:
        """Test Section properties work correctly."""
        if not sample_csv_path.exists():
            pytest.skip(f"Sample file not found: {sample_csv_path}")

        event = TranscriptParser.parse_csv(sample_csv_path)

        for section in event.sections:
            # Test text property
            text = section.text
            assert text
            assert len(text) > 0

            # Test speakers property
            speakers = section.speakers
            assert len(speakers) > 0

            # Test __len__
            assert len(section) == len(section.utterances)
