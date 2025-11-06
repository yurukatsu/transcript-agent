"""Domain models for transcript data."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class SectionType(str, Enum):
    """Section types in a transcript."""

    PRESENTATION = "presentation"
    QA = "q-and-a"


class Speaker(BaseModel):
    """Speaker information."""

    speaker_id: str
    first_name: str = ""
    last_name: str = ""
    company_name: str = ""
    position: str = ""
    is_organizer: bool = Field(default=False, alias="organizer_flag")
    is_identified: bool = Field(default=False, alias="identified_flag")

    model_config = ConfigDict(populate_by_name=True)

    @property
    def full_name(self) -> str:
        """Get speaker's full name."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.speaker_id


class Utterance(BaseModel):
    """A single utterance/speech in the transcript."""

    number: int
    speaker: Speaker
    text: str
    qa_from: str = ""  # For Q&A sections, references which question this answers

    def __str__(self) -> str:
        """String representation of utterance."""
        return f"[{self.number}] {self.speaker.full_name}: {self.text[:100]}..."


class Section(BaseModel):
    """A section of the transcript (e.g., presentation or Q&A)."""

    section_type: SectionType
    utterances: list[Utterance] = Field(default_factory=list)

    @property
    def text(self) -> str:
        """Get combined text of all utterances in the section."""
        return "\n\n".join(utterance.text for utterance in self.utterances)

    @property
    def speakers(self) -> list[Speaker]:
        """Get unique speakers in this section."""
        speaker_map = {u.speaker.speaker_id: u.speaker for u in self.utterances}
        return list(speaker_map.values())

    def __len__(self) -> int:
        """Number of utterances in the section."""
        return len(self.utterances)


class EventMetadata(BaseModel):
    """Metadata for a transcript event."""

    model_config = ConfigDict(populate_by_name=True)

    event_id: str
    date_lastedited: datetime
    end_time: datetime
    country: str
    ric: str  # Reuters Instrument Code


class Event(BaseModel):
    """Complete transcript event with all sections."""

    metadata: EventMetadata
    sections: list[Section] = Field(default_factory=list)

    @property
    def presentation_section(self) -> Section | None:
        """Get the presentation section."""
        for section in self.sections:
            if section.section_type == SectionType.PRESENTATION:
                return section
        return None

    @property
    def qa_section(self) -> Section | None:
        """Get the Q&A section."""
        for section in self.sections:
            if section.section_type == SectionType.QA:
                return section
        return None

    @property
    def all_speakers(self) -> list[Speaker]:
        """Get all unique speakers across all sections."""
        speaker_map = {}
        for section in self.sections:
            for speaker in section.speakers:
                speaker_map[speaker.speaker_id] = speaker
        return list(speaker_map.values())

    @property
    def full_text(self) -> str:
        """Get combined text of all sections."""
        return "\n\n---\n\n".join(section.text for section in self.sections)


class Summary(BaseModel):
    """Summary of transcript content."""

    summary_text: str
    key_points: list[str] = Field(default_factory=list)


class Headings(BaseModel):
    """Structured headings for the transcript."""

    main_heading: str
    sub_headings: list[str] = Field(default_factory=list)


class Keywords(BaseModel):
    """Extracted keywords and topics."""

    keywords: list[str] = Field(default_factory=list)
    topics: list[str] = Field(default_factory=list)


class ProcessedEvent(BaseModel):
    """Event with processed analysis results."""

    event: Event
    summary: Summary | None = None
    headings: Headings | None = None
    keywords: Keywords | None = None
    processed_at: datetime = Field(default_factory=datetime.now)

    @property
    def has_analysis(self) -> bool:
        """Check if any analysis has been performed."""
        return any([self.summary, self.headings, self.keywords])
