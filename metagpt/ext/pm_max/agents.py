"""MetaGPT adapter boundary for PM Max specialist work."""

from enum import Enum
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


def _load_local_schema():
    schema_path = Path(__file__).with_name("schema.py")
    spec = spec_from_file_location("pm_max_schema", schema_path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


if __package__:
    from .schema import ArtifactDocument, ArtifactKind, ArtifactSection, ArtifactStatus
else:
    _schema = _load_local_schema()
    ArtifactDocument = _schema.ArtifactDocument
    ArtifactKind = _schema.ArtifactKind
    ArtifactSection = _schema.ArtifactSection
    ArtifactStatus = _schema.ArtifactStatus


class AgentRole(str, Enum):
    """PM Max specialist roles backed by MetaGPT adapters."""

    PRODUCT_MANAGER = "product_manager"
    ARCHITECT = "architect"
    PROJECT_MANAGER = "project_manager"
    RESEARCH_HELPER = "research_helper"


class AgentRequest(BaseModel):
    """Request passed from PM Max orchestration into an adapter."""

    run_id: str
    role: AgentRole
    prompt: str
    context: dict[str, Any] = Field(default_factory=dict)


class AgentResult(BaseModel):
    """Normalized response returned by a PM Max adapter."""

    run_id: str
    role: AgentRole
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class MetaGPTAgentBoundary:
    """Boundary object for future MetaGPT role invocation."""

    def product_manager(self, request: AgentRequest) -> AgentResult:
        """Invoke the Product Manager adapter."""
        raise NotImplementedError("Product Manager adapter is not configured")

    def architect(self, request: AgentRequest) -> AgentResult:
        """Invoke the Architect adapter."""
        raise NotImplementedError("Architect adapter is not configured")

    def project_manager(self, request: AgentRequest) -> AgentResult:
        """Invoke the Project Manager adapter."""
        raise NotImplementedError("Project Manager adapter is not configured")

    def research_helper(self, request: AgentRequest) -> AgentResult:
        """Invoke the Research Helper adapter."""
        raise NotImplementedError("Research Helper adapter is not configured")


ROLE_LABELS: dict[AgentRole, str] = {
    AgentRole.PRODUCT_MANAGER: "Product Manager",
    AgentRole.ARCHITECT: "Architect",
    AgentRole.PROJECT_MANAGER: "Project Manager",
    AgentRole.RESEARCH_HELPER: "Research Helper",
}


def normalize_agent_result(
    result: AgentResult,
    artifact_id: str,
    title: str,
    kind: ArtifactKind,
) -> ArtifactDocument:
    """Convert a specialist result into a canonical PM Max artifact."""
    return ArtifactDocument(
        artifact_id=artifact_id,
        title=title,
        kind=kind,
        status=ArtifactStatus.DRAFT,
        sections=_sections_from_markdown(result.content),
        attributed_to=[ROLE_LABELS[result.role]],
    )


def _sections_from_markdown(content: str) -> list[ArtifactSection]:
    lines = content.strip().splitlines()
    sections: list[ArtifactSection] = []
    current_heading = ""
    current_body: list[str] = []

    for line in lines:
        if line.startswith("## "):
            if current_heading:
                sections.append(_build_section(current_heading, current_body))
            current_heading = line[3:].strip()
            current_body = []
        else:
            current_body.append(line)

    if current_heading:
        sections.append(_build_section(current_heading, current_body))
    elif content.strip():
        sections.append(
            ArtifactSection(
                section_id="summary",
                heading="Summary",
                body=content.strip(),
            )
        )

    return sections


def _build_section(heading: str, body_lines: list[str]) -> ArtifactSection:
    return ArtifactSection(
        section_id=heading.lower().replace(" ", "_"),
        heading=heading,
        body="\n".join(body_lines).strip(),
    )
