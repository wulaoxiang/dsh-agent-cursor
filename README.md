# DSH Agent Cursor

A Windows cursor halo that makes it obvious when **DeepSeek Harness (DSH)** is operating your computer.

[English](#english) · [中文](#中文)

![DSH Agent Cursor demo](docs/demo.png)

---

## English

### What it does

When the agent runs a DSH tool, a mint-green halo appears around the mouse pointer:

- a thin mint ring with a soft glow
- a slowly rotating highlight arc
- four fine tick marks
- a small **AI** pill above the pointer

When the operation finishes, the halo turns into a **✓ DONE** badge and stays visible for about one second.

The halo:

- is **click-through** — it never blocks the page underneath
- **does not take focus** — it will not pull you out of the window you are using
- **does not replace the Windows cursor** — your cursor theme stays intact

### Why a plugin instead of a prompt?

A prompt or skill can only remind the agent to turn an indicator on. This project is a DSH Host plugin: it listens to `tools/execute` and `tools/result`, so every DSH tool call is covered automatically — terminal commands, file edits, browser automation, BOSS, MCP tools, and anything else that runs through DSH.

It is installed into a DSH profile, so **new sessions inherit it**.

### Requirements

- Windows 10 or Windows 11
- DSH Desktop with the plugin manager
- Python **3.10+**
- [PySide6](https://pypi.org/project/PySide6/)
- A desktop session. The halo is a transparent always-on-top window.

### Install

```powershell
git clone https://github.com/wulaoxiang/dsh-agent-cursor.git
cd dsh-agent-cursor
python -m pip install PySide6
```

Verify that the same Python environment can import PySide6:

```powershell
python -c "import PySide6; print(PySide6.__version__)"
```

Then install the local bundle:

1. Open DSH Desktop.
2. Go to **Plugins** (插件).
3. Choose **Add plugin** (添加插件).
4. Select the cloned `dsh-agent-cursor` folder — the one containing `package.json` and `cordis.patch.yml`.
5. Enable **DSH Agent Cursor** if it is not enabled automatically.
6. Run any DSH tool, or open a new session and ask the agent to do something on the computer.

The plugin finds `pythonw.exe` automatically through `PATH`, `PYTHONW`, `CONDA_PREFIX`, and common Python installation folders. If your Python is not discoverable, set `pythonwPath` in `cordis.patch.yml` before installing (see below).

### Manual test

You can verify the indicator without DSH:

```powershell
cd indicator
.\start.ps1
.\stop.ps1
```

If PowerShell blocks the script:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\start.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\stop.ps1
```

### Configuration

The default configuration is in `cordis.patch.yml`:

```yaml
- insert:
    - id: agent-cursor
      name: 'dsh-agent-cursor'
      config:
        debounceMs: 800
```

Optional values:

| Key | Default | Meaning |
|---|---|---|
| `debounceMs` | `800` | How long the halo stays after the last tool call before it hides |
| `pythonwPath` | auto-detected | Absolute path to the `pythonw.exe` that has PySide6 installed |
| `indicatorDir` | `<plugin>/indicator` | Folder containing `agent-cursor.py`, `start.ps1`, `stop.ps1` |

If you install from a fixed folder and want an explicit interpreter:

```yaml
      config:
        debounceMs: 800
        pythonwPath: 'C:\Users\you\AppData\Local\Programs\Python\Python312\pythonw.exe'
```

### How it works

```text
DSH tool call
    │
    ├─ tools/execute  ──► plugin counts active calls
    │                         │
    │                         └─ first call: spawn pythonw indicator/agent-cursor.py
    │
    ├─ tool runs (terminal / browser / MCP / …)
    │
    └─ tools/result / finally
                          │
                          └─ no active calls: write stop.flag after debounce
                                                    │
                                                    └─ indicator shows ✓ DONE and exits
```

The plugin keeps a set of active `callId`s, so parallel tool calls share one halo. It ignores `ask_user_question`, because waiting for a human is not a computer operation.

### Privacy

- No network requests.
- No screen capture, OCR, or clipboard access.
- The indicator reads only the cursor position.
- Runtime files (`cursor.pid`, `stop.flag`, `plugin.log`) stay inside the plugin's `indicator/` folder.

### Limitations

- **Windows only.** The transparent click-through window uses Windows desktop behaviors.
- **Tool calls only.** The halo covers DSH tool execution. A `run_in_background` job that continues after its tool call returns will not keep the halo on.
- **Not a system cursor replacement.** It is an overlay, not a new `.cur` file. This avoids breaking a user's custom cursor scheme.
- **Python + PySide6 required.** If PySide6 is missing, the plugin loads but cannot show the halo.
- **`ask_user_question` is excluded** so the halo does not stay on while a question is waiting.

### Troubleshooting

**No halo appears**

1. Check `indicator/plugin.log` for `PLUGIN active` and `pythonw=...`.
2. If it says `pythonw=NOT FOUND`, set `pythonwPath` in `cordis.patch.yml` and reinstall.
3. Run `python -c "import PySide6"` with the same Python that owns `pythonw.exe`.
4. Confirm the plugin is enabled, and test in a new session.

**Halo stays on**

```powershell
cd indicator
.\stop.ps1
```

Or delete `indicator/stop.flag` manually and stop the `pythonw` process.

**Halo is visible but clicks pass through to the page**

That is intentional. The overlay uses `WindowTransparentForInput` plus `WS_EX_TRANSPARENT`.

### Development

```text
.
├── index.js                 # DSH Host plugin
├── cordis.patch.yml         # bundle patch
├── package.json
├── locale/
│   ├── en.json
│   └── zh.json
├── docs/
│   ├── DETAIL.md
│   └── demo.png
├── icon.svg
└── indicator/
    ├── agent-cursor.py      # PySide6 transparent overlay
    ├── start.ps1            # manual launcher
    └── stop.ps1             # manual stop
```

The overlay is a frameless, always-on-top `QWidget` with `WA_TranslucentBackground`, `WindowTransparentForInput`, and `WindowDoesNotAcceptFocus`. It polls `QCursor.pos()` every 16 ms and paints with `QPainter`.

### Uninstall

Remove the plugin in DSH **Plugins**, then delete the cloned folder.

### License

MIT. See [LICENSE](LICENSE).

---

## 中文

### 这是什么

当 AI 通过 **DeepSeek Harness（DSH）** 操作电脑时，鼠标旁边会出现一个薄荷绿色光环：

- 细薄荷绿圆环 + 柔和外发光
- 一圈缓慢旋转的高光弧
- 四个方向的细刻度
- 鼠标上方一个小 **AI** 胶囊

操作结束时，光环变成 **✓ DONE**，保持约 1 秒后消失。

它：

- **点击穿透**，不会挡住下面的页面
- **不抢焦点**，不会把你正在用的窗口切走
- **不替换 Windows 系统光标**，不会改坏你的光标主题

### 为什么做成插件，而不是 skill

skill 只能“提醒”AI 去打开指示器；这是一个 DSH Host 插件，监听 `tools/execute` 和 `tools/result`，所以所有 DSH 工具调用都会自动覆盖：终端、文件修改、浏览器自动化、BOSS、MCP 工具，以及其他通过 DSH 执行的操作。

插件安装在 DSH profile 里，**新开会话也会自动生效**。

### 环境要求

- Windows 10 / Windows 11
- 带插件管理器的 DSH Desktop
- Python **3.10+**
- [PySide6](https://pypi.org/project/PySide6/)
- 需要桌面会话；光环是一个透明置顶窗口

### 安装

```powershell
git clone https://github.com/wulaoxiang/dsh-agent-cursor.git
cd dsh-agent-cursor
python -m pip install PySide6
```

确认同一个 Python 环境能导入 PySide6：

```powershell
python -c "import PySide6; print(PySide6.__version__)"
```

然后在 DSH Desktop 里：

1. 打开 **插件**
2. 点 **添加插件**
3. 选择克隆下来的 `dsh-agent-cursor` 文件夹（里面有 `package.json` 和 `cordis.patch.yml`）
4. 确认 **DSH Agent Cursor** 已启用
5. 随便让 AI 执行一个工具操作，或新开会话测试

插件会自动从 `PATH`、`PYTHONW`、`CONDA_PREFIX` 和常见 Python 安装目录里找 `pythonw.exe`。如果找不到，安装前在 `cordis.patch.yml` 里设置 `pythonwPath`。

### 手动测试

不经过 DSH 也可以先看效果：

```powershell
cd indicator
.\start.ps1
.\stop.ps1
```

如果 PowerShell 拦截脚本：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\start.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\stop.ps1
```

### 配置

默认配置在 `cordis.patch.yml`：

```yaml
- insert:
    - id: agent-cursor
      name: 'dsh-agent-cursor'
      config:
        debounceMs: 800
```

可选配置：

| 键 | 默认值 | 说明 |
|---|---|---|
| `debounceMs` | `800` | 最后一次工具调用结束后，光环再保留多久 |
| `pythonwPath` | 自动检测 | 安装了 PySide6 的 `pythonw.exe` 绝对路径 |
| `indicatorDir` | `<插件目录>/indicator` | 指示器脚本所在目录 |

如果需要显式指定解释器：

```yaml
      config:
        debounceMs: 800
        pythonwPath: 'C:\Users\you\AppData\Local\Programs\Python\Python312\pythonw.exe'
```

### 工作原理

- 插件监听 `tools/execute`，第一个活动工具调用时启动 `pythonw indicator/agent-cursor.py`
- 用 `callId` 集合处理并行工具调用，多个工具共用一个光环
- 所有工具结束后，等 `debounceMs`，写 `stop.flag`
- 指示器看到 `stop.flag` 后显示 **✓ DONE**，约 1 秒后退出
- `ask_user_question` 被排除，因为“等待用户回答”不算电脑操作

### 隐私

- 不联网
- 不截屏、不做 OCR、不读剪贴板
- 只读取鼠标位置
- 运行文件 `cursor.pid`、`stop.flag`、`plugin.log` 都留在 `indicator/` 目录

### 限制

- **仅 Windows**：依赖 Windows 的透明、点击穿透窗口行为
- **只覆盖工具调用期间**：`run_in_background` 的后台进程在工具调用返回后继续跑时，光环不会一直保持
- **不是替换系统光标**：它是叠加层，不是 `.cur` 文件；这样不会破坏用户自己的光标方案
- **需要 Python + PySide6**：缺少 PySide6 时插件能加载，但不会出现光环

### 常见问题

**没有光环**

1. 看 `indicator/plugin.log` 是否有 `PLUGIN active` 和 `pythonw=...`
2. 如果显示 `pythonw=NOT FOUND`，在 `cordis.patch.yml` 设置 `pythonwPath` 后重新安装
3. 用同一个 Python 执行 `python -c "import PySide6"`
4. 确认插件已启用，最好新开会话测试

**光环不消失**

```powershell
cd indicator
.\stop.ps1
```

或者删除 `indicator/stop.flag`，并结束对应的 `pythonw` 进程。

**能看见光环，但鼠标可以点到下面的页面**

这是设计如此：窗口使用了 `WindowTransparentForInput` 和 `WS_EX_TRANSPARENT`。

### 开发结构

```text
.
├── index.js                 # DSH Host 插件
├── cordis.patch.yml         # bundle patch
├── package.json
├── locale/
│   ├── en.json
│   └── zh.json
├── docs/
│   ├── DETAIL.md
│   └── demo.png
├── icon.svg
└── indicator/
    ├── agent-cursor.py      # PySide6 透明叠加层
    ├── start.ps1            # 手动启动
    └── stop.ps1             # 手动停止
```

### 卸载

在 DSH **插件**里移除插件，然后删除克隆下来的文件夹。

### 许可证

MIT，见 [LICENSE](LICENSE)。
