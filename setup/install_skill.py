#!/usr/bin/env python3
"""Copy the skill folder into the place your AI tool reads skills from (macOS / Windows / Linux).

  python setup/install_skill.py claude        -> ~/.claude/skills/real3d-explainer-shorts   (Claude Code, all projects)
  python setup/install_skill.py claude-project PROJECT_DIR -> PROJECT_DIR/.claude/skills/...
  python setup/install_skill.py antigravity   -> ~/.gemini/config/skills/... and legacy ~/.gemini/antigravity/skills/... (Antigravity, all workspaces)
  python setup/install_skill.py codex         -> ~/.codex/skills/real3d-explainer-shorts   (Codex CLI, all projects)
  python setup/install_skill.py agents PROJECT_DIR -> PROJECT_DIR/.agents/skills/... (Antigravity workspace, Codex repo, other Agent-Skills tools)
  python setup/install_skill.py zip           -> dist/real3d-explainer-shorts.zip (upload in Claude.ai: Settings > Capabilities > Skills)
Skill folders differ between tool versions; if your tool looks elsewhere, copy skills/real3d-explainer-shorts there by hand.
"""
import shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / 'skills' / 'real3d-explainer-shorts'
IGNORE = shutil.ignore_patterns('__pycache__', '*.pyc', '.DS_Store')


def copy_to(dest: Path):
    dest = dest / SKILL.name
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(SKILL, dest, ignore=IGNORE)
    print('Installed to', dest)


def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    t = sys.argv[1]
    home = Path.home()
    if t == 'claude':
        copy_to(home / '.claude' / 'skills')
    elif t == 'claude-project':
        copy_to(Path(sys.argv[2]) / '.claude' / 'skills')
    elif t == 'antigravity':
        copy_to(home / '.gemini' / 'config' / 'skills')
        copy_to(home / '.gemini' / 'antigravity' / 'skills')
    elif t == 'codex':
        copy_to(home / '.codex' / 'skills')
    elif t == 'agents':
        copy_to(Path(sys.argv[2]) / '.agents' / 'skills')
    elif t == 'zip':
        out = ROOT / 'dist'; out.mkdir(exist_ok=True)
        tmp = out / '_tmp'; shutil.rmtree(tmp, ignore_errors=True)
        shutil.copytree(SKILL, tmp / SKILL.name, ignore=IGNORE)
        z = shutil.make_archive(str(out / SKILL.name), 'zip', tmp)
        shutil.rmtree(tmp); print('Wrote', z)
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
