"""Parser for transcript CSV files."""

from collections import defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd

from src.models import Event, EventMetadata, Section, SectionType, Speaker, Utterance


class TranscriptParser:
    """Parser for converting CSV transcript files to domain models."""

    @staticmethod
    def _parse_datetime(date_str: str) -> datetime:
        """Parse datetime string from CSV."""
        return datetime.fromisoformat(date_str.replace(" ", "T"))

    @staticmethod
    def _create_speaker(row: pd.Series) -> Speaker:
        """Create Speaker object from CSV row."""
        return Speaker(
            speaker_id=str(row["speaker_id"]) if pd.notna(row["speaker_id"]) else "",
            first_name=str(row["first_name"]) if pd.notna(row["first_name"]) else "",
            last_name=str(row["last_name"]) if pd.notna(row["last_name"]) else "",
            company_name=str(row["company_name"]) if pd.notna(row["company_name"]) else "",
            position=str(row["position"]) if pd.notna(row["position"]) else "",
            organizer_flag=bool(int(row["organizer_flag"])) if pd.notna(row["organizer_flag"]) else False,
            identified_flag=bool(int(row["identified_flag"])) if pd.notna(row["identified_flag"]) else False,
        )

    @staticmethod
    def _create_utterance(row: pd.Series, speaker: Speaker) -> Utterance:
        """Create Utterance object from CSV row."""
        return Utterance(
            number=int(row["number"]),
            speaker=speaker,
            text=str(row["text"]) if pd.notna(row["text"]) else "",
            qa_from=str(row["qa_from"]) if pd.notna(row["qa_from"]) else "",
        )

    @classmethod
    def parse_dataframe(cls, df: pd.DataFrame) -> Event:
        """
        Parse a pandas DataFrame into an Event object.

        Args:
            df: pandas DataFrame containing transcript data

        Returns:
            Event object containing structured transcript data

        Raises:
            ValueError: If the DataFrame is empty or missing required columns
        """
        if df.empty:
            msg = "DataFrame is empty"
            raise ValueError(msg)

        # Validate required columns
        required_columns = [
            "EventID",
            "date_lastedited",
            "EndTime",
            "Country",
            "RIC",
            "number",
            "section_name",
            "speaker_id",
            "text",
        ]
        missing_columns = set(required_columns) - set(df.columns)
        if missing_columns:
            msg = f"Missing required columns: {missing_columns}"
            raise ValueError(msg)

        # Create event metadata from first row
        first_row = df.iloc[0]
        metadata = EventMetadata(
            event_id=str(first_row["EventID"]),
            date_lastedited=cls._parse_datetime(first_row["date_lastedited"]),
            end_time=cls._parse_datetime(first_row["EndTime"]),
            country=str(first_row["Country"]),
            ric=str(first_row["RIC"]),
        )

        # Group utterances by section
        sections_dict: dict[str, list[Utterance]] = defaultdict(list)

        for _, row in df.iterrows():
            speaker = cls._create_speaker(row)
            utterance = cls._create_utterance(row, speaker)
            section_name = str(row["section_name"]) if pd.notna(row["section_name"]) else "presentation"
            sections_dict[section_name].append(utterance)

        # Create Section objects
        sections = []
        for section_name, utterances in sections_dict.items():
            # Map section name to SectionType
            section_type = SectionType.QA if section_name == "q-and-a" else SectionType.PRESENTATION

            # Sort utterances by number
            utterances.sort(key=lambda u: u.number)

            sections.append(Section(section_type=section_type, utterances=utterances))

        # Sort sections: presentation first, then Q&A
        sections.sort(key=lambda s: 0 if s.section_type == SectionType.PRESENTATION else 1)

        return Event(metadata=metadata, sections=sections)

    @classmethod
    def parse_csv(cls, file_path: str | Path) -> Event:
        """
        Parse a transcript CSV file into an Event object.

        Args:
            file_path: Path to the CSV file

        Returns:
            Event object containing structured transcript data

        Raises:
            FileNotFoundError: If the CSV file does not exist
            ValueError: If the CSV file is malformed or missing required columns
        """
        file_path = Path(file_path)
        if not file_path.exists():
            msg = f"File not found: {file_path}"
            raise FileNotFoundError(msg)

        # Read CSV with pipe delimiter
        df = pd.read_csv(file_path, sep="|")

        return cls.parse_dataframe(df)

    @classmethod
    def parse_directory(cls, directory_path: str | Path) -> list[Event]:
        """
        Parse all CSV files in a directory.

        Args:
            directory_path: Path to directory containing CSV files

        Returns:
            List of Event objects
        """
        directory_path = Path(directory_path)
        if not directory_path.is_dir():
            msg = f"Not a directory: {directory_path}"
            raise NotADirectoryError(msg)

        events = []
        for csv_file in sorted(directory_path.glob("*.csv")):
            try:
                event = cls.parse_csv(csv_file)
                events.append(event)
            except Exception as e:
                print(f"Error parsing {csv_file}: {e}")

        return events
