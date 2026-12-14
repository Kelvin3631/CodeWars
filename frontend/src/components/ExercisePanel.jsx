import { useState } from 'react'
import Editor from '@monaco-editor/react'
import ReactMarkdown from 'react-markdown'
import { CheckCircle2, Eraser, Loader2, Play, RotateCcw, Send, Sparkles, XCircle } from 'lucide-react'
import api, { errorMessage } from '../api'
import { ErrorBox } from './ui'
import { useIsDark } from '../hooks/useTheme'
import { AlertTriangle } from 'lucide-react'

const STATUS_LABEL = {
  ok: 'Finished', compilation_error: 'Compilation error', runtime_error: 'Runtime error',
  time_limit_exceeded: 'Time limit exceeded', memory_limit_exceeded: 'Memory limit exceeded', internal_error: 'Execution error',
}
const TEST_LABEL = {
  passed: 'Passed', incorrect_output: 'Incorrect output', compilation_error: 'Compilation error',
  runtime_error: 'Runtime error', time_limit_exceeded: 'Time limit exceeded', memory_limit_exceeded: 'Memory limit exceeded',
}

/* Editor themes: syntax colours (pink / green / amber / cyan) are deliberately NOT violet,
   so code stays distinct from the UI accent colour. */
function defineThemes(monaco) {
  const rules = (dark) => [
    { token: 'comment', foreground: dark ? '6B7280' : '6B7280', fontStyle: 'italic' },
    { token: 'keyword', foreground: dark ? 'F472B6' : 'BE185D' },
    { token: 'keyword.control', foreground: dark ? 'F472B6' : 'BE185D' },
    { token: 'string', foreground: dark ? '86EFAC' : '15803D' },
    { token: 'number', foreground: dark ? 'FBBF24' : 'B45309' },
    { token: 'type', foreground: dark ? '67E8F9' : '0E7490' },
    { token: 'type.identifier', foreground: dark ? '67E8F9' : '0E7490' },
    { token: 'identifier', foreground: dark ? 'E2E8F0' : '1E293B' },
    { token: 'delimiter', foreground: dark ? '94A3B8' : '475569' },
    { token: 'operator', foreground: dark ? 'FDA4AF' : 'BE123C' },
  ]
  monaco.editor.defineTheme('cw-dark', {
    base: 'vs-dark', inherit: true, rules: rules(true),
    colors: {
      'editor.background': '#0D0B14', 'editor.foreground': '#E2E8F0',
      'editorLineNumber.foreground': '#4B4466', 'editorLineNumber.activeForeground': '#A78BFA',
      'editor.lineHighlightBackground': '#1A1230', 'editor.lineHighlightBorder': '#00000000',
      'editor.selectionBackground': '#8B5CF655', 'editor.inactiveSelectionBackground': '#8B5CF633',
      'editorCursor.foreground': '#C084FC', 'editorIndentGuide.background1': '#24183F',
      'editorWidget.background': '#181526', 'editorWidget.border': '#35264D',
      'scrollbarSlider.background': '#35264D99', 'scrollbarSlider.hoverBackground': '#8B5CF699',
    },
  })
  monaco.editor.defineTheme('cw-light', {
    base: 'vs', inherit: true, rules: rules(false),
    colors: {
      'editor.background': '#FBFAFF', 'editorLineNumber.foreground': '#A8A1C2',
      'editorLineNumber.activeForeground': '#6D28D9', 'editor.lineHighlightBackground': '#F1EDFA',
      'editor.selectionBackground': '#8B5CF633', 'editorCursor.foreground': '#7C3AED',
    },
  })
}

export default function ExercisePanel({ exercise, monacoLanguage, onSubmitted, runnerAvailable = true, languageName = 'This language' }) {
  const dark = useIsDark()
  const [code, setCode] = useState(exercise.starter_code)
  const [stdin, setStdin] = useState(exercise.sample_tests[0]?.input ?? '')
  const [busy, setBusy] = useState('') // '' | 'run' | 'submit'
  const [run, setRun] = useState(null)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [aiFeedback, setAiFeedback] = useState('')
  const [aiBusy, setAiBusy] = useState(false)
  const [aiError, setAiError] = useState('')

  const doRun = async () => {
    setBusy('run'); setError(''); setResult(null)
    try {
      setRun((await api.post(`/exercises/${exercise.id}/run`, { source_code: code, stdin })).data)
    } catch (e) { setError(errorMessage(e)) } finally { setBusy('') }
  }

  const requestAiFeedback = async (submissionId) => {
    setAiBusy(true); setAiError(''); setAiFeedback('')
    try {
      const response = (await api.post(`/exercises/${exercise.id}/ai-feedback`, { submission_id: submissionId })).data
      setAiFeedback(response.feedback || '')
    } catch (e) { setAiError(errorMessage(e, 'AI feedback is temporarily unavailable.')) }
    finally { setAiBusy(false) }
  }

  const doSubmit = async () => {
    setBusy('submit'); setError(''); setRun(null); setAiFeedback(''); setAiError('')
    let submissionId = null
    try {
      const r = (await api.post(`/exercises/${exercise.id}/submit`, { source_code: code })).data
      setResult(r)
      submissionId = r.id
      onSubmitted?.(r)
    } catch (e) { setError(errorMessage(e)) } finally { setBusy('') }
    if (submissionId) requestAiFeedback(submissionId)
  }

  const clearOutput = () => { setRun(null); setResult(null); setError(''); setAiFeedback(''); setAiError('') }
  const reset = () => { setCode(exercise.starter_code); clearOutput() }

  return (
    <div className="card overflow-hidden">
      <div className="border-b border-line p-4">
        <div className="flex flex-wrap items-center gap-2">
          <h3 className="font-semibold">{exercise.title}</h3>
          <span className="rounded-full border border-brand/30 bg-brand/15 px-2.5 py-0.5 text-xs capitalize text-brand-ink">{exercise.kind.replace('_', ' ')}</span>
          {exercise.passed && <span className="flex items-center gap-1 text-xs text-success"><CheckCircle2 size={14} /> Passed</span>}
          {!exercise.is_mandatory && <span className="text-xs text-muted">optional</span>}
        </div>
        <div className="prose-cw mt-3 text-sm"><ReactMarkdown>{exercise.description}</ReactMarkdown></div>
        {exercise.sample_tests.length > 0 && (
          <div className="mt-2 grid gap-2 sm:grid-cols-2">
            {exercise.sample_tests.map((t, i) => (
              <div key={i} className="rounded-lg border border-line bg-inset p-2 font-mono text-xs ">
                <div className="text-muted">Sample {i + 1} input</div><pre className="whitespace-pre-wrap">{t.input || '(none)'}</pre>
                <div className="mt-1 text-muted">Expected output</div><pre className="whitespace-pre-wrap">{t.expected_output}</pre>
              </div>
            ))}
          </div>
        )}
        <p className="mt-2 text-xs text-muted">
          Graded on {exercise.sample_tests.length + exercise.hidden_test_count} tests ({exercise.hidden_test_count} hidden) · pass mark {exercise.passing_score}% · {exercise.attempts} attempt{exercise.attempts === 1 ? '' : 's'}
        </p>
      </div>

      <Editor
        height="320px" language={monacoLanguage} value={code} onChange={(v) => setCode(v ?? '')}
        theme={dark ? 'cw-dark' : 'cw-light'} beforeMount={defineThemes}
        options={{ minimap: { enabled: false }, fontSize: 14, lineNumbers: 'on', automaticLayout: true, autoIndent: 'full', formatOnPaste: true, tabSize: 4, scrollBeyondLastLine: false, fontFamily: 'JetBrains Mono, ui-monospace, Consolas, monospace', fontLigatures: true, padding: { top: 12, bottom: 12 }, renderLineHighlight: 'line', smoothScrolling: true }}
      />

      {!runnerAvailable && (
        <div role="status" className="flex items-start gap-2 border-t border-amber-500/30 bg-amber-500/10 p-3 text-sm text-amber-800 dark:text-amber-200">
          <AlertTriangle size={16} className="mt-0.5 shrink-0" />
          <span>{languageName} code can’t be run on this server yet, so Run and Submit are turned off. You can still read the lesson and write your solution.</span>
        </div>
      )}
      <div className="flex flex-wrap items-center gap-2 border-t border-line p-3">
        <button className="btn-secondary" onClick={doRun} disabled={!!busy || !runnerAvailable}>
          {busy === 'run' ? <Loader2 size={16} className="animate-spin" /> : <Play size={16} />} Run Code
        </button>
        <button className="btn-primary" onClick={doSubmit} disabled={!!busy || !runnerAvailable}>
          {busy === 'submit' ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />} Submit Answer
        </button>
        <button className="btn-secondary" onClick={reset} disabled={!!busy}><RotateCcw size={16} /> Reset Code</button>
        <button className="btn-secondary" onClick={clearOutput} disabled={!!busy}><Eraser size={16} /> Clear Output</button>
      </div>

      <div className="grid gap-3 border-t border-line p-3 md:grid-cols-3">
        <div>
          <label className="label" htmlFor={`stdin-${exercise.id}`}>Program input (stdin)</label>
          <textarea id={`stdin-${exercise.id}`} className="input h-28 font-mono" value={stdin} onChange={(e) => setStdin(e.target.value)} spellCheck={false} />
        </div>
        <div className="md:col-span-2">
          <div className="label">Console</div>
          <div className="code-surface h-28 overflow-auto p-3 text-xs" aria-live="polite">
            {busy && <span className="text-muted">{busy === 'run' ? 'Running…' : 'Evaluating against test cases…'}</span>}
            {!busy && !run && !result && !error && <span className="text-muted">Output appears here.</span>}
            {error && <span className="text-danger">{error}</span>}
            {run && (
              <>
                <div className={run.status === 'ok' ? 'text-success' : 'text-danger'}>
                  ● {STATUS_LABEL[run.status] || run.status}{run.time != null && ` · ${run.time}s`}
                </div>
                {run.compile_output && <pre className="whitespace-pre-wrap text-red-300">{run.compile_output}</pre>}
                {run.stdout && <pre className="whitespace-pre-wrap">{run.stdout}</pre>}
                {run.stderr && <pre className="whitespace-pre-wrap text-red-300">{run.stderr}</pre>}
              </>
            )}
            {result && <span className="text-muted">See the assessment result below.</span>}
          </div>
        </div>
      </div>

      {result && (
        <div className="space-y-3 border-t border-line p-4" aria-live="polite">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h4 className="font-semibold">Assessment Result</h4>
            <span className={`rounded-full px-3 py-1 text-sm font-medium ${result.exercise_passed ? 'bg-success/15 text-emerald-700 dark:text-success' : 'bg-amber-500/15 text-amber-700 dark:text-amber-300'}`}>
              {result.exercise_passed ? 'Passed' : 'Not yet completed'}
            </span>
          </div>
          <div className="text-sm">Test cases passed: <b>{result.passed_tests}/{result.total_tests}</b> · Score: <b>{result.score}%</b> (need {result.passing_score}%)</div>
          <p className="text-sm">{result.message}</p>
          {result.lesson_completed && <p className="text-sm font-medium text-brand-ink">Lesson completed! The next lesson is now unlocked.</p>}
          <section className="overflow-hidden rounded-xl border border-brand/30 bg-brand/5" aria-live="polite">
            <div className="flex items-center gap-2 border-b border-brand/20 px-4 py-3">
              <Sparkles size={18} className="text-brand-ink" />
              <h5 className="font-semibold">AI Code Tutor</h5>
              <span className="ml-auto rounded-full bg-brand/15 px-2 py-0.5 text-xs text-brand-ink">Learning feedback</span>
            </div>
            <div className="p-4">
              {aiBusy && <div className="flex items-center gap-2 text-sm text-muted"><Loader2 size={16} className="animate-spin" /> Analyzing your code and preparing feedback…</div>}
              {!aiBusy && aiFeedback && <div className="prose-cw text-sm"><ReactMarkdown>{aiFeedback}</ReactMarkdown></div>}
              {!aiBusy && aiError && <div className="space-y-2 text-sm"><p className="text-amber-700 dark:text-amber-300">{aiError}</p><button className="btn-secondary" onClick={() => requestAiFeedback(result.id)}><Sparkles size={15} /> Try AI feedback again</button></div>}
              {!aiBusy && !aiFeedback && !aiError && <p className="text-sm text-muted">Your tutor feedback will appear here after submission.</p>}
            </div>
          </section>
          {result.compile_output && <pre className="code-surface overflow-auto p-3 text-xs text-red-300">{result.compile_output}</pre>}
          {result.error_output && <pre className="code-surface overflow-auto p-3 text-xs text-red-300">{result.error_output}</pre>}
          <ul className="space-y-2">
            {result.results.map((t) => (
              <li key={t.index} className="rounded-lg border border-line p-2 text-sm">
                <div className="flex items-center gap-2">
                  {t.passed ? <CheckCircle2 size={16} className="text-success" /> : <XCircle size={16} className="text-danger" />}
                  <span>Test {t.index}{t.hidden ? ' (hidden)' : ''}: {TEST_LABEL[t.status] || t.status}</span>
                </div>
                {!t.hidden && !t.passed && (
                  <div className="mt-2 grid gap-2 font-mono text-xs sm:grid-cols-3">
                    <div><div className="text-muted">Input</div><pre className="whitespace-pre-wrap">{t.input || '(none)'}</pre></div>
                    <div><div className="text-muted">Expected</div><pre className="whitespace-pre-wrap">{t.expected}</pre></div>
                    <div><div className="text-muted">Your output</div><pre className="whitespace-pre-wrap">{t.actual || '(empty)'}</pre></div>
                  </div>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
