"""Markdown formatter for transcript data."""

from src.models import Event, ProcessedEvent, Section, SectionType, Utterance


class MarkdownFormatter:
    """Formatter to convert transcript objects to markdown."""

    @staticmethod
    def format_utterance(utterance: Utterance) -> str:
        """
        Format a single utterance as markdown.

        Args:
            utterance: Utterance object to format

        Returns:
            Markdown formatted string
        """
        speaker_info = utterance.speaker.full_name
        if utterance.speaker.company_name:
            speaker_info += f" ({utterance.speaker.company_name})"
        if utterance.speaker.position:
            speaker_info += f" - {utterance.speaker.position}"

        return f"**{speaker_info}**\n\n{utterance.text}"

    @staticmethod
    def format_section(section: Section) -> str:
        """
        Format a section as markdown.

        Args:
            section: Section object to format

        Returns:
            Markdown formatted string
        """
        section_title = "Presentation" if section.section_type == SectionType.PRESENTATION else "Q&A"
        lines = [f"## {section_title}\n"]

        for utterance in section.utterances:
            lines.append(MarkdownFormatter.format_utterance(utterance))
            lines.append("")  # Empty line between utterances

        return "\n".join(lines)

    @staticmethod
    def format_event(event: Event, include_metadata: bool = True) -> str:
        """
        Format an entire event as markdown.

        Args:
            event: Event object to format
            include_metadata: Whether to include event metadata

        Returns:
            Markdown formatted string
        """
        lines = []

        if include_metadata:
            # Title
            lines.append(f"# Transcript: {event.metadata.ric}\n")

            # Metadata section
            lines.append("## Event Information\n")
            lines.append(f"- **Event ID**: {event.metadata.event_id}")
            lines.append(f"- **Country**: {event.metadata.country}")
            lines.append(f"- **RIC**: {event.metadata.ric}")
            lines.append(f"- **Date**: {event.metadata.end_time.strftime('%Y-%m-%d %H:%M:%S')}")
            lines.append(f"- **Last Edited**: {event.metadata.date_lastedited.strftime('%Y-%m-%d %H:%M:%S')}")
            lines.append("")

            # Speakers section
            speakers = event.all_speakers
            lines.append("## Speakers\n")
            for speaker in speakers:
                speaker_line = f"- **{speaker.full_name}**"
                if speaker.company_name:
                    speaker_line += f" - {speaker.company_name}"
                if speaker.position:
                    speaker_line += f" ({speaker.position})"
                if speaker.is_organizer:
                    speaker_line += " [Organizer]"
                lines.append(speaker_line)
            lines.append("")

        # Sections
        for section in event.sections:
            lines.append(MarkdownFormatter.format_section(section))

        return "\n".join(lines)

    @staticmethod
    def format_processed_event(
        processed_event: ProcessedEvent,
        include_metadata: bool = True,
        include_analysis: bool = True,
    ) -> str:
        """
        Format a processed event with analysis results as markdown.

        Args:
            processed_event: ProcessedEvent object to format
            include_metadata: Whether to include event metadata
            include_analysis: Whether to include analysis results

        Returns:
            Markdown formatted string
        """
        lines = []

        # Add base event markdown
        lines.append(MarkdownFormatter.format_event(processed_event.event, include_metadata=include_metadata))

        # Add analysis results if available and requested
        if include_analysis and processed_event.has_analysis:
            lines.append("\n---\n")
            lines.append("# Analysis Results\n")

            if processed_event.summary:
                lines.append("## Summary\n")
                lines.append(processed_event.summary.summary_text)
                lines.append("")

                if processed_event.summary.key_points:
                    lines.append("### Key Points\n")
                    for point in processed_event.summary.key_points:
                        lines.append(f"- {point}")
                    lines.append("")

            if processed_event.keywords:
                if processed_event.keywords.keywords:
                    lines.append("## Keywords\n")
                    lines.append(", ".join(f"`{kw}`" for kw in processed_event.keywords.keywords))
                    lines.append("")

                if processed_event.keywords.topics:
                    lines.append("## Topics\n")
                    for topic in processed_event.keywords.topics:
                        lines.append(f"- {topic}")
                    lines.append("")

            if processed_event.headings:
                lines.append("## Suggested Headings\n")
                lines.append(f"**Main**: {processed_event.headings.main_heading}\n")
                if processed_event.headings.sub_headings:
                    lines.append("**Sub-headings**:")
                    for sub_heading in processed_event.headings.sub_headings:
                        lines.append(f"- {sub_heading}")
                    lines.append("")

            lines.append(f"*Processed at: {processed_event.processed_at.strftime('%Y-%m-%d %H:%M:%S')}*")

        return "\n".join(lines)
