"""Repository invariant tests converted from AGENTS.md."""

import subprocess
from pathlib import Path
from hashlib import sha1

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


# Audience guard, initial reviewed containment #179. Exact public tree pin:
# the three containment pages were independently inspected; the other existing
# pages are frozen only to prevent an unreviewed replacement, not certified safe.
PUBLIC_BUHLER_BLOBS = {
    "buhler/claims.html": "8a72a362e7646cc33c8e4aef02dad96580287f4a",
    "buhler/errata.html": "711cf1ba71bc8d863c4773477463cc097f3f9fe1",
    "buhler/index.html": "e8a4c124874df92945773fa04d77e887cc05a1ae",
    "buhler/lesson31.html": "4be5a826228343f5ef9069a72cdb0612fcde134d",
    "buhler/numerals-ranges.html": "feb4f27b942b743d34a0dacd7444142ec7b8efa8",
    "buhler/teacher31.html": "20dc67eb6eb3d6e9d17ae0b7699eb231e51b6555",
    "buhler/v2/index.html": "ce03c93ba67d9bf3fd4f084e87b70456746cba18",
}


def _git_blob_oid(data: bytes) -> str:
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return sha1(header + data).hexdigest()


def _require_public_buhler_allowlist(actual: dict, approved: dict) -> None:
    # Never echo unexpected filenames or payload (this is a public CI log).
    if actual.keys() != approved.keys():
        raise AssertionError("Public Buhler path allowlist changed; private review required.")
    for path, blob in approved.items():
        if actual[path] != blob:
            raise AssertionError(f"Public Buhler bytes changed: {path}; private review required.")


def test_public_buhler_surface() -> None:
    """Freeze exact reviewed public replacements and the existing file inventory."""
    base = REPO_ROOT / "buhler"
    if base.is_symlink() or not base.is_dir():
        raise AssertionError("Public Buhler directory missing or not a real directory.")
    actual = {}
    for path in base.rglob("*"):
        if path.is_symlink():
            raise AssertionError("Unexpected symlink in public Buhler tree.")
        if path.is_file():
            actual[path.relative_to(REPO_ROOT).as_posix()] = _git_blob_oid(path.read_bytes())
        elif not path.is_dir():
            raise AssertionError("Unexpected file type in public Buhler tree.")
    _require_public_buhler_allowlist(actual, PUBLIC_BUHLER_BLOBS)


def test_public_buhler_guard_controls() -> None:
    """Synthetic only; no real key, exercise, answer, student data or diagram."""
    p = "buhler/lesson31.html"
    safe = b"<!doctype html><html><body><main><h1>Synthetic public intro</h1></main></body></html>"
    approved = {p: _git_blob_oid(safe)}
    _require_public_buhler_allowlist(dict(approved), approved)
    def reject(actual):
        try:
            _require_public_buhler_allowlist(actual, approved)
        except AssertionError:
            return
        raise AssertionError("Synthetic audience violation was accepted.")
    for extra in (
        b"<p>SYNTHETIC_TEACHER_ONLY_KEY</p>",
        b"<svg><text>SYNTHETIC_COMPLETED_DIAGRAM</text></svg>",
        b"<div hidden>SYNTHETIC_HIDDEN_ANSWER</div>",
        b"<details><summary>Hint</summary>SYNTHETIC_ANSWER</details>",
        b"<script type='application/json'>{\"synthetic_answer\":true}</script>",
        b"<a href='/admin/synthetic'>Synthetic private destination</a>",
        b"<!-- SYNTHETIC_HIDDEN_PAYLOAD -->",
    ):
        reject({p: _git_blob_oid(safe + extra)})
    reject(dict(approved, **{"buhler/unapproved.json": _git_blob_oid(b"{}")}))
    reject({})
