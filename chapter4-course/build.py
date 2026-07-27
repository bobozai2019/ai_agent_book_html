import importlib.util
import subprocess
import sys
from pathlib import Path

COURSE_DIR = Path(__file__).resolve().parent
ROOT = COURSE_DIR.parent.parent
SKILL = Path.home() / ".codex" / "skills" / "interactive-learning-html"
SCAFFOLD = SKILL / "scripts" / "scaffold_course.py"
SOURCE = ROOT / "book" / "chapter4.md"

subprocess.run([
    sys.executable, str(SCAFFOLD), str(SOURCE), "--output", str(COURSE_DIR),
    "--title", "工具", "--course-label", "AI Agent Engineering · Chapter 4",
    "--hero-title", "先理解工具如何连接世界，", "--hero-emphasis", "再亲手调试 Agent 的行动系统",
    "--description", "围绕智能运营 Agent，学习工具设计、MCP、协作和异步架构。",
    "--sidebar-title", "工具系统学习路径",
], check=True)
spec = importlib.util.spec_from_file_location("chapter4_customize", COURSE_DIR / "customize.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.main()
