"""Repository invariant tests converted from AGENTS.md."""

import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_no_local_main_branch() -> None:
    """master is the only truth; retired decoy branch 'main' must not exist."""
    result = subprocess.run(
        ["git", "show-ref", "--verify", "--quiet", "refs/heads/main"],
        cwd=REPO_ROOT,
        capture_output=True,
        check=False,
    )
    assert result.returncode != 0, "Decoy branch 'main' must not exist; use 'master'."


def test_no_repo_mcp_config() -> None:
    """Repo carries no .mcp.json."""
    assert not (REPO_ROOT / ".mcp.json").exists()


def test_campus_generators_present() -> None:
    """Canonical mastery generators exist in scripts/campus/."""
    campus_dir = REPO_ROOT / "scripts" / "campus"
    assert (campus_dir / "mastery_map_build.py").is_file()
    assert (campus_dir / "mastery_build.py").is_file()


def test_memory_store_index_exists() -> None:
    """Committed memory store has MEMORY.md index."""
    memory_index = (
        REPO_ROOT / ".claude" / "projects" / "gasyoun.github.io" / "memory" / "MEMORY.md"
    )
    assert memory_index.is_file()
