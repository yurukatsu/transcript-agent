import pandas as pd

from src.parser import TranscriptParser
from src.markdown_formatter import MarkdownFormatter

df = pd.read_csv("./data/transcripts/US_IQV.N_2025-10-28T13-00-00.csv", sep="|")

# トランスクリプトをパース
event = TranscriptParser.parse_dataframe(df)

# Markdown形式に変換
markdown = MarkdownFormatter.format_event(event, include_metadata=True)

# ファイルに保存
with open("output.md", "w") as f:
    f.write(markdown)

