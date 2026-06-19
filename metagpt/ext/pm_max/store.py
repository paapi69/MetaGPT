"""Filesystem-backed artifact storage for PM Max."""

import json
import shutil
from datetime import datetime
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from pydantic import BaseModel, Field


def _load_local_schema():
    schema_path = Path(__file__).with_name("schema.py")
    spec = spec_from_file_location("pm_max_schema", schema_path)
    module = module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


if __package__:
    from .schema import (
        ApprovalMetadata,
        ArtifactDocument,
        ArtifactSection,
        ArtifactStatus,
        JobRecord,
        RunSession,
        RunStage,
        utc_now,
    )
else:
    _schema = _load_local_schema()
    ApprovalMetadata = _schema.ApprovalMetadata
    ArtifactDocument = _schema.ArtifactDocument
    ArtifactSection = _schema.ArtifactSection
    ArtifactStatus = _schema.ArtifactStatus
    JobRecord = _schema.JobRecord
    RunSession = _schema.RunSession
    RunStage = _schema.RunStage
    utc_now = _schema.utc_now


class PMMaxStoreError(RuntimeError):
    """Visible PM Max storage error."""


class ExportBundleManifest(BaseModel):
    """Manifest written with a PM Max export bundle."""

    bundle_id: str
    run_id: str
    exported_at: datetime
    included_artifact_ids: list[str] = Field(default_factory=list)
    artifact_files: dict[str, str] = Field(default_factory=dict)
    handoff_pack_file: str = "handoff-pack.md"
    format: str = "markdown"


class PMMaxStore:
    """Local filesystem store for runs, artifacts, versions, and exports."""

    def __init__(self, root: Path | str):
        self.root = Path(root)

    def run_dir(self, run_id: str) -> Path:
        """Return directory for one run."""
        return self.root / run_id

    def save_run(self, run: RunSession) -> None:
        """Persist run metadata as canonical JSON."""
        run_dir = self.run_dir(run.run_id)
        run_dir.mkdir(parents=True, exist_ok=True)
        _write_json(run_dir / "run.json", run.model_dump(mode="json"))

    def load_run(self, run_id: str) -> RunSession:
        """Load run metadata."""
        path = self.run_dir(run_id) / "run.json"
        if not path.exists():
            raise PMMaxStoreError(f"Run {run_id} was not found.")
        return RunSession.model_validate_json(path.read_text(encoding="utf-8"))

    def save_artifact(self, run_id: str, artifact: ArtifactDocument) -> None:
        """Persist artifact JSON and rendered Markdown."""
        artifact_dir = self.run_dir(run_id) / "artifacts"
        markdown_dir = self.run_dir(run_id) / "markdown"
        artifact_dir.mkdir(parents=True, exist_ok=True)
        markdown_dir.mkdir(parents=True, exist_ok=True)

        _write_json(artifact_dir / f"{artifact.artifact_id}.json", artifact.model_dump(mode="json"))
        (markdown_dir / f"{artifact.artifact_id}.md").write_text(
            artifact.render_markdown(),
            encoding="utf-8",
        )

    def load_artifact(self, run_id: str, artifact_id: str) -> ArtifactDocument:
        """Load one artifact by id."""
        path = self.run_dir(run_id) / "artifacts" / f"{artifact_id}.json"
        if not path.exists():
            raise PMMaxStoreError(f"Artifact {artifact_id} for run {run_id} was not found.")
        return ArtifactDocument.model_validate_json(path.read_text(encoding="utf-8"))

    def load_artifacts(self, run_id: str) -> list[ArtifactDocument]:
        """Load all artifacts for a run sorted by artifact id."""
        artifact_dir = self.run_dir(run_id) / "artifacts"
        if not artifact_dir.exists():
            return []
        return [
            ArtifactDocument.model_validate_json(path.read_text(encoding="utf-8"))
            for path in sorted(artifact_dir.glob("*.json"))
        ]

    def save_job(self, job: JobRecord) -> None:
        """Persist one background-capable job record."""
        job_dir = self.run_dir(job.run_id) / "jobs"
        job_dir.mkdir(parents=True, exist_ok=True)
        _write_json(job_dir / f"{job.job_id}.json", job.model_dump(mode="json"))

    def load_jobs(self, run_id: str) -> list[JobRecord]:
        """Load persisted jobs for a run sorted by job id."""
        job_dir = self.run_dir(run_id) / "jobs"
        if not job_dir.exists():
            return []
        return [
            JobRecord.model_validate_json(path.read_text(encoding="utf-8"))
            for path in sorted(job_dir.glob("*.json"))
        ]

    def revise_artifact(
        self,
        run_id: str,
        artifact_id: str,
        sections: list[ArtifactSection],
    ) -> ArtifactDocument:
        """Create a new current artifact version and archive the previous version."""
        current = self.load_artifact(run_id, artifact_id)
        self._archive_artifact_version(run_id, current)
        revised = current.model_copy(
            update={
                "sections": sections,
                "version": current.version + 1,
                "status": ArtifactStatus.DRAFT,
                "approval": ApprovalMetadata(),
                "last_updated_at": utc_now(),
            }
        )
        self.save_artifact(run_id, revised)
        return revised

    def load_artifact_version(self, run_id: str, artifact_id: str, version: int) -> ArtifactDocument:
        """Load an archived artifact version."""
        path = self.run_dir(run_id) / "versions" / f"{artifact_id}-v{version}.json"
        if not path.exists():
            raise PMMaxStoreError(f"Artifact {artifact_id} version {version} for run {run_id} was not found.")
        return ArtifactDocument.model_validate_json(path.read_text(encoding="utf-8"))

    def assemble_export_bundle(self, run_id: str, bundle_id: str) -> ExportBundleManifest:
        """Write an export bundle and return its manifest."""
        run = self.load_run(run_id)
        if run.stage != RunStage.EXPORT_READY:
            raise PMMaxStoreError(f"Run {run_id} is not export-ready.")
        export_dir = self.run_dir(run_id) / "exports" / bundle_id
        export_dir.mkdir(parents=True, exist_ok=True)

        artifacts = [artifact for artifact in self.load_artifacts(run_id) if artifact.include_in_export]
        artifact_files: dict[str, str] = {}

        for artifact in artifacts:
            filename = f"{artifact.artifact_id}.md"
            source = self.run_dir(run_id) / "markdown" / filename
            target = export_dir / filename
            if source.exists():
                shutil.copyfile(source, target)
            else:
                target.write_text(artifact.render_markdown(), encoding="utf-8")
            artifact_files[artifact.artifact_id] = filename

        (export_dir / "handoff-pack.md").write_text(
            _render_handoff_pack(artifacts),
            encoding="utf-8",
        )

        manifest = ExportBundleManifest(
            bundle_id=bundle_id,
            run_id=run_id,
            exported_at=utc_now(),
            included_artifact_ids=list(artifact_files.keys()),
            artifact_files=artifact_files,
        )
        _write_json(export_dir / "manifest.json", manifest.model_dump(mode="json"))
        return manifest

    def _archive_artifact_version(self, run_id: str, artifact: ArtifactDocument) -> None:
        version_dir = self.run_dir(run_id) / "versions"
        version_dir.mkdir(parents=True, exist_ok=True)
        _write_json(
            version_dir / f"{artifact.artifact_id}-v{artifact.version}.json",
            artifact.model_dump(mode="json"),
        )


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _render_handoff_pack(artifacts: list[ArtifactDocument]) -> str:
    parts = ["# PM Max Handoff Pack"]
    for artifact in artifacts:
        parts.extend([f"## {artifact.title}", artifact.render_markdown()])
    return "\n\n".join(parts)
