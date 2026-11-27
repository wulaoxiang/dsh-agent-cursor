# DSH Agent Cursor

A Windows cursor halo that shows when DeepSeek Harness is operating your computer.

When a DSH tool runs, a mint-green ring appears around the pointer with an **AI** pill. When the last tool finishes, it changes to **✓ DONE** for about one second. The overlay is click-through and never takes focus.

## Install

See the full bilingual instructions in [README.md](../README.md).

```powershell
git clone https://github.com/wulaoxiang/dsh-agent-cursor.git
cd dsh-agent-cursor
python -m pip install PySide6
```

Then add the folder in DSH **Plugins → Add plugin**.

## Requirements

- Windows 10/11
- DSH Desktop
- Python 3.10+ with PySide6
- `pythonw.exe` available, or configured through `pythonwPath`

## Notes

This plugin listens to `tools/execute` and `tools/result`, so it covers every DSH tool call. It does not keep the halo on for background jobs after the tool call returns.
