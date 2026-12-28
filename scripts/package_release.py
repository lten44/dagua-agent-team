"""Build a clean archive from an explicit list. No Git history or local config."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
RELEASE = "Dagua-Agent-Team-Projects-preview5-experimental.zip"
FILES = (
    "scripts/team.py", "tests/test_projects.py", "PROJECTS.md",
    "scripts/session_store.py", "tests/test_sessions.py", "SESSIONS.md",
    "HOST-TEST.md", "tests/test_host.py",
    "tests/test_dsh_desktop.py",
    "README.md", "README.en.md", "LICENSE", "SECURITY.md", "CONTRIBUTING.md",
    "CHANGELOG.md", "SKILL.md", "settings.example.json", "agents/openai.yaml",
    "docs/demo.gif", "scripts/dispatch.py", "scripts/blind_review.py",
    "scripts/doctor.py", "scripts/demo.py", "scripts/selftest.py",
    "scripts/package_release.py", "tests/test_team.py", "tests/test_adapters.py",
    "tests/test_portable.py", ".github/workflows/portable.yml",
    ".github/workflows/test.yml", ".gitignore", ".gitattributes",
)


def package(root, target):
    root = root.resolve()
    for name in FILES:
        path = root / name
        if path.resolve() != path or not path.is_file():
            raise ValueError("Missing or redirected release file: " + name)
    config = json.loads((root / "settings.example.json").read_text(encoding="utf-8-sig"))
    if config != {"agy_exe":"", "dsh_launcher":"", "dsh_route":[], "claude_exe":"", "claude_model":"", "acp_agents":{}}:
        raise ValueError("Reset the example to empty settings before release")
    target.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(target, "x", compression=ZIP_DEFLATED) as archive:
        for name in FILES:
            archive.writestr("dagua-agent-team/" + name, (root / name).read_bytes())
    with ZipFile(target) as archive:
        if archive.testzip() or len(archive.namelist()) != len(FILES):
            raise ValueError("Archive verification failed")
    return hashlib.sha256(target.read_bytes()).hexdigest()


if __name__ == "__main__":
    output = ROOT / "dist" / RELEASE
    print(package(ROOT, output), output.name)
