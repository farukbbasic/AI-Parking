import { useState, useCallback } from 'react'
import DropZone from './components/DropZone'
import StatsBar from './components/StatsBar'
import ResultPanel from './components/ResultPanel'

const API_BASE = import.meta.env.VITE_API_URL || ''

const styles = {
  header: {
    borderBottom: '1px solid var(--border)',
    padding: '0 40px',
    height: 60,
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    background: 'var(--surface)',
  },
  logo: { display: 'flex', alignItems: 'center', gap: 10 },
  logoIcon: { fontSize: 24 },
  logoText: { fontWeight: 700, fontSize: 17, letterSpacing: '-0.02em' },
  logoSub: { fontSize: 12, color: 'var(--muted)', fontWeight: 400 },
  statusDot: {
    width: 8, height: 8, borderRadius: '50%', display: 'inline-block', marginRight: 6,
  },
  statusText: { fontSize: 12, color: 'var(--muted)' },
  main: { flex: 1, padding: '32px 40px', maxWidth: 1280, margin: '0 auto', width: '100%' },
  section: { marginBottom: 24 },
  sectionTitle: {
    fontSize: 12, fontWeight: 600, color: 'var(--muted)',
    textTransform: 'uppercase', letterSpacing: '0.07em', marginBottom: 12,
  },
  analyzeBtn: {
    width: '100%',
    marginTop: 16,
    padding: '14px',
    fontSize: 15,
    fontWeight: 600,
    background: 'var(--accent)',
    color: '#fff',
    borderRadius: 'var(--radius)',
    border: 'none',
    fontFamily: 'inherit',
    cursor: 'pointer',
    transition: 'background 0.15s, opacity 0.15s',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  error: {
    background: 'rgba(239,68,68,0.1)',
    border: '1px solid rgba(239,68,68,0.3)',
    color: '#fca5a5',
    borderRadius: 8,
    padding: '12px 16px',
    fontSize: 13,
    marginTop: 12,
  },
  spinner: {
    width: 18, height: 18,
    border: '2px solid rgba(255,255,255,0.3)',
    borderTop: '2px solid #fff',
    borderRadius: '50%',
    animation: 'spin 0.7s linear infinite',
  },
  footer: {
    textAlign: 'center',
    padding: '16px',
    fontSize: 12,
    color: 'var(--muted)',
    borderTop: '1px solid var(--border)',
  },
}

const spinKeyframes = `
  @keyframes spin { to { transform: rotate(360deg); } }
`

export default function App() {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [apiOk, setApiOk] = useState(null)

  // Health check on mount
  useState(() => {
    fetch(`${API_BASE}/health`)
      .then(r => r.json())
      .then(d => setApiOk(d.model_loaded))
      .catch(() => setApiOk(false))
  })

  const handleFile = useCallback(f => {
    setFile(f)
    setResult(null)
    setError(null)
  }, [])

  async function analyze() {
    if (!file) return
    setLoading(true)
    setError(null)
    setResult(null)

    const formData = new FormData()
    formData.append('image', file)

    try {
      const res = await fetch(`${API_BASE}/analyze-image`, {
        method: 'POST',
        body: formData,
      })
      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || `HTTP ${res.status}`)
      }
      const data = await res.json()
      setResult(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <style>{spinKeyframes}</style>

      {/* Header */}
      <header style={styles.header}>
        <div style={styles.logo}>
          <span style={styles.logoIcon}>🅿️</span>
          <div>
            <div style={styles.logoText}>Smart Parking AI</div>
            <div style={styles.logoSub}>YOLOv8 · PKLot · Automatic Detection</div>
          </div>
        </div>
        <div style={styles.statusText}>
          <span style={{
            ...styles.statusDot,
            background: apiOk === null ? '#f59e0b' : apiOk ? 'var(--green)' : 'var(--red)',
          }} />
          {apiOk === null ? 'Connecting…' : apiOk ? 'API online' : 'Model not loaded'}
        </div>
      </header>

      {/* Main */}
      <main style={styles.main}>

        {/* Upload */}
        <section style={styles.section}>
          <div style={styles.sectionTitle}>Upload Image</div>
          <DropZone onFile={handleFile} />

          {error && <div style={styles.error}>⚠ {error}</div>}

          <button
            style={{
              ...styles.analyzeBtn,
              opacity: (!file || loading) ? 0.55 : 1,
              cursor: (!file || loading) ? 'not-allowed' : 'pointer',
              background: loading ? 'var(--accent-h)' : 'var(--accent)',
            }}
            onClick={analyze}
            disabled={!file || loading}
          >
            {loading
              ? <><div style={styles.spinner} /> Analyzing…</>
              : '🔍 Analyze Parking Lot'
            }
          </button>
        </section>

        {/* Results */}
        {result && (
          <>
            <section style={styles.section}>
              <div style={styles.sectionTitle}>Summary</div>
              <StatsBar data={result} />
            </section>

            <section style={styles.section}>
              <div style={styles.sectionTitle}>Detection Results</div>
              <ResultPanel data={result} />
            </section>
          </>
        )}
      </main>

      <footer style={styles.footer}>
        Smart Parking AI · IUS Project · YOLOv8 + PKLot
      </footer>
    </>
  )
}
