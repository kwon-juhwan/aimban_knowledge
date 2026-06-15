from dataclasses import dataclass

@dataclass
class GenerationResult:
    id: int
    tool_type: str
    output_markdown: str
    model: str
