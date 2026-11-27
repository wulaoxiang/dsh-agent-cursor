import { spawn, execFileSync } from 'node:child_process'
import {
  appendFileSync,
  existsSync,
  mkdirSync,
  readdirSync,
  rmSync,
  writeFileSync,
} from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = dirname(fileURLToPath(import.meta.url))
const DEFAULT_INDICATOR_DIR = join(HERE, 'indicator')
const LOG_NAME = 'plugin.log'
const IS_WINDOWS = process.platform === 'win32'

function writeLog(dir, line) {
  try {
    mkdirSync(dir, { recursive: true })
    appendFileSync(join(dir, LOG_NAME), `${new Date().toISOString()} ${line}\n`, 'utf8')
  } catch {
    // Logging must never break a tool call.
  }
}

function wherePythonw() {
  try {
    const output = execFileSync('where.exe', ['pythonw.exe'], {
      encoding: 'utf8',
      windowsHide: true,
    })
    return output.split(/\r?\n/).map((line) => line.trim()).find(Boolean) || null
  } catch {
    return null
  }
}

function findPythonw(explicit) {
  const candidates = []
  if (explicit) candidates.push(String(explicit))
  if (process.env.PYTHONW) candidates.push(process.env.PYTHONW)
  if (process.env.CONDA_PREFIX) candidates.push(join(process.env.CONDA_PREFIX, 'pythonw.exe'))

  const onPath = wherePythonw()
  if (onPath) candidates.push(onPath)

  const pythonRoots = []
  if (process.env.LOCALAPPDATA) {
    pythonRoots.push(join(process.env.LOCALAPPDATA, 'Programs', 'Python'))
  }
  if (process.env.USERPROFILE) {
    pythonRoots.push(join(process.env.USERPROFILE, 'anaconda3'))
    pythonRoots.push(join(process.env.USERPROFILE, 'miniconda3'))
  }

  for (const root of pythonRoots) {
    try {
      for (const entry of readdirSync(root, { withFileTypes: true })) {
        if (entry.isDirectory()) candidates.push(join(root, entry.name, 'pythonw.exe'))
      }
      candidates.push(join(root, 'pythonw.exe'))
    } catch {
      // The directory does not exist on this machine.
    }
  }

  return candidates.find((candidate) => existsSync(candidate)) || null
}

function startIndicator(dir, pythonw) {
  const script = join(dir, 'agent-cursor.py')
  if (!IS_WINDOWS) {
    writeLog(dir, 'SKIP start: Windows only')
    return false
  }
  if (!existsSync(script) || !pythonw) {
    writeLog(dir, `SKIP start: missing ${!existsSync(script) ? script : 'pythonw.exe'}`)
    return false
  }
  try {
    rmSync(join(dir, 'stop.flag'), { force: true })
    const child = spawn(pythonw, [script], {
      detached: true,
      stdio: 'ignore',
      windowsHide: true,
    })
    child.unref()
    writeLog(dir, `START indicator pid=${child.pid}`)
    return true
  } catch (error) {
    writeLog(dir, `ERROR start: ${String(error)}`)
    return false
  }
}

function stopIndicator(dir) {
  try {
    writeFileSync(join(dir, 'stop.flag'), 'stop', 'utf8')
    writeLog(dir, 'STOP requested')
  } catch (error) {
    writeLog(dir, `ERROR stop: ${String(error)}`)
  }
}

export function apply(ctx, config = {}) {
  const dir = String(config.indicatorDir || DEFAULT_INDICATOR_DIR)
  const pythonw = findPythonw(config.pythonwPath)
  const debounceMs = Math.max(150, Number(config.debounceMs) || 800)

  writeLog(dir, `PLUGIN active indicatorDir=${dir} pythonw=${pythonw || 'NOT FOUND'}`)

  const active = new Set()
  let stopTimer = null
  let started = false

  const clearStopTimer = () => {
    if (stopTimer) {
      clearTimeout(stopTimer)
      stopTimer = null
    }
  }

  const begin = (id) => {
    if (active.has(id)) return
    active.add(id)
    if (active.size === 1) {
      clearStopTimer()
      if (!started) started = startIndicator(dir, pythonw)
    }
  }

  const end = (id) => {
    if (!active.delete(id)) return
    if (active.size === 0) {
      clearStopTimer()
      stopTimer = setTimeout(() => {
        if (active.size === 0 && started) {
          started = false
          stopIndicator(dir)
        }
      }, debounceMs)
    }
  }

  const onExecute = async (exec, next) => {
    const id = String(exec.callId)
    const shouldShow = exec.name !== 'ask_user_question'
    if (shouldShow) begin(id)
    try {
      return await next()
    } finally {
      if (shouldShow) end(id)
    }
  }

  const onResult = (exec) => {
    if (exec.name !== 'ask_user_question') end(String(exec.callId))
  }

  ctx.on('tools/execute', onExecute)
  ctx.on('tools/result', onResult)

  ctx.effect(() => {
    return () => {
      clearStopTimer()
      if (started) {
        started = false
        stopIndicator(dir)
      }
      active.clear()
    }
  })
}
