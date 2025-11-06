"""LangChain agents for transcript analysis."""

from typing import Annotated, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.language_models import BaseChatModel
from langgraph.graph import StateGraph
from langgraph.graph.message import add_messages

from src.models import Event, Headings, Keywords, ProcessedEvent, Summary


class TranscriptAnalysisState(TypedDict):
    """State for transcript analysis workflow."""

    messages: Annotated[list, add_messages]
    event: Event
    catchy_title: str | None
    executive_summary: str | None
    key_points: list[str] | None
    keywords: list[str] | None
    topics: list[str] | None


class TranscriptAnalysisAgent:
    """Agent for analyzing transcripts and generating summaries."""

    def __init__(self, llm: BaseChatModel):
        """
        Initialize the transcript analysis agent.

        Args:
            llm: Language model to use.
        """
        self.llm = llm
        self.workflow = self._build_workflow()

    def _generate_catchy_title(self, state: TranscriptAnalysisState) -> TranscriptAnalysisState:
        """Generate a catchy title for the transcript."""
        event = state["event"]

        # Get presentation text (first 3000 chars for context)
        presentation_text = ""
        if event.presentation_section:
            presentation_text = event.presentation_section.text[:3000]

        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are a professional content writer specializing in creating engaging headlines.
Your task is to create a catchy, attention-grabbing title for a financial earnings call transcript.

Guidelines:
- Make it concise (max 10-12 words)
- Highlight the most newsworthy or interesting aspect
- Use strong, active language
- Make it compelling for investors and analysts
- Include key numbers or achievements if they're impressive
- Avoid generic phrases like "Q3 Results" - be specific about what makes this notable
"""),
            HumanMessage(content=f"""Create a catchy title for this earnings call transcript.

Company: {event.metadata.ric}
Country: {event.metadata.country}
Date: {event.metadata.end_time.strftime('%Y-%m-%d')}

Opening remarks:
{presentation_text}

Generate ONLY the title, nothing else."""),
        ])

        response = self.llm.invoke(prompt.format_messages())
        catchy_title = response.content.strip().strip('"').strip("'")

        state["catchy_title"] = catchy_title
        state["messages"].append(HumanMessage(content=f"Generated title: {catchy_title}"))

        return state

    def _generate_executive_summary(self, state: TranscriptAnalysisState) -> TranscriptAnalysisState:
        """Generate an executive summary of the transcript."""
        event = state["event"]

        # Get full presentation text
        presentation_text = ""
        if event.presentation_section:
            presentation_text = event.presentation_section.text

        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are a senior financial analyst creating executive summaries.
Your task is to create a concise, informative executive summary of an earnings call.

Guidelines:
- Keep it to 3-4 paragraphs maximum
- First paragraph: Overall performance and key headline numbers
- Second paragraph: Major business developments and strategic initiatives
- Third paragraph: Outlook and forward-looking statements
- Use clear, professional language
- Include specific numbers and metrics
- Focus on material information that would interest investors
"""),
            HumanMessage(content=f"""Create an executive summary for this earnings call.

Company: {event.metadata.ric}
Date: {event.metadata.end_time.strftime('%Y-%m-%d')}

Presentation:
{presentation_text}

Generate a comprehensive executive summary."""),
        ])

        response = self.llm.invoke(prompt.format_messages())
        executive_summary = response.content.strip()

        state["executive_summary"] = executive_summary
        state["messages"].append(HumanMessage(content="Generated executive summary"))

        return state

    def _extract_key_points(self, state: TranscriptAnalysisState) -> TranscriptAnalysisState:
        """Extract key points from the transcript."""
        event = state["event"]

        presentation_text = ""
        if event.presentation_section:
            presentation_text = event.presentation_section.text

        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are a financial analyst extracting key points from earnings calls.

Guidelines:
- Extract 5-7 most important points
- Each point should be concise (one sentence)
- Focus on financial metrics, business developments, and forward guidance
- Use specific numbers where available
- Prioritize material information
"""),
            HumanMessage(content=f"""Extract key points from this earnings call.

Company: {event.metadata.ric}

Presentation:
{presentation_text}

Return ONLY a numbered list of key points, one per line, in this format:
1. First key point
2. Second key point
etc."""),
        ])

        response = self.llm.invoke(prompt.format_messages())
        content = response.content.strip()

        # Parse the numbered list
        key_points = []
        for line in content.split("\n"):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith("-") or line.startswith("•")):
                # Remove numbering/bullets
                point = line.lstrip("0123456789.-•) ").strip()
                if point:
                    key_points.append(point)

        state["key_points"] = key_points
        state["messages"].append(HumanMessage(content=f"Extracted {len(key_points)} key points"))

        return state

    def _extract_keywords_and_topics(self, state: TranscriptAnalysisState) -> TranscriptAnalysisState:
        """Extract keywords and topics from the transcript."""
        event = state["event"]

        full_text = event.full_text[:5000]  # Use first 5000 chars

        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are a financial analyst extracting keywords and topics from earnings calls.

Guidelines:
- Extract 5-10 most relevant keywords (single words or short phrases)
- Extract 3-5 main topics/themes
- Focus on business areas, financial metrics, and strategic initiatives
- Be specific and relevant to the content
"""),
            HumanMessage(content=f"""Extract keywords and topics from this earnings call.

Transcript excerpt:
{full_text}

Return in this exact format:
KEYWORDS: keyword1, keyword2, keyword3, ...
TOPICS: topic1, topic2, topic3, ..."""),
        ])

        response = self.llm.invoke(prompt.format_messages())
        content = response.content.strip()

        # Parse keywords and topics
        keywords = []
        topics = []

        for line in content.split("\n"):
            line = line.strip()
            if line.startswith("KEYWORDS:"):
                keywords_str = line.replace("KEYWORDS:", "").strip()
                keywords = [kw.strip() for kw in keywords_str.split(",") if kw.strip()]
            elif line.startswith("TOPICS:"):
                topics_str = line.replace("TOPICS:", "").strip()
                topics = [t.strip() for t in topics_str.split(",") if t.strip()]

        state["keywords"] = keywords
        state["topics"] = topics
        state["messages"].append(
            HumanMessage(content=f"Extracted {len(keywords)} keywords and {len(topics)} topics")
        )

        return state

    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for transcript analysis."""
        workflow = StateGraph(TranscriptAnalysisState)

        # Add nodes
        workflow.add_node("generate_title", self._generate_catchy_title)
        workflow.add_node("generate_summary", self._generate_executive_summary)
        workflow.add_node("extract_key_points", self._extract_key_points)
        workflow.add_node("extract_keywords", self._extract_keywords_and_topics)

        # Define edges (sequential execution)
        workflow.set_entry_point("generate_title")
        workflow.add_edge("generate_title", "generate_summary")
        workflow.add_edge("generate_summary", "extract_key_points")
        workflow.add_edge("extract_key_points", "extract_keywords")
        workflow.set_finish_point("extract_keywords")

        return workflow.compile()

    def analyze(self, event: Event) -> ProcessedEvent:
        """
        Analyze a transcript event and generate title, summary, and key points.

        Args:
            event: Event object to analyze

        Returns:
            ProcessedEvent with analysis results
        """
        initial_state: TranscriptAnalysisState = {
            "messages": [],
            "event": event,
            "catchy_title": None,
            "executive_summary": None,
            "key_points": None,
            "keywords": None,
            "topics": None,
        }

        # Run the workflow
        final_state = self.workflow.invoke(initial_state)

        # Create ProcessedEvent
        summary = Summary(
            summary_text=final_state["executive_summary"] or "",
            key_points=final_state["key_points"] or [],
        )

        keywords = Keywords(
            keywords=final_state["keywords"] or [],
            topics=final_state["topics"] or [],
        )

        headings = Headings(
            main_heading=final_state["catchy_title"] or "",
            sub_headings=[],  # Could be extended
        )

        return ProcessedEvent(
            event=event,
            summary=summary,
            keywords=keywords,
            headings=headings,
        )
