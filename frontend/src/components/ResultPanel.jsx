import { useState } from 'react'

const API_BASE = import.meta.env.VITE_API_URL || ''

const styles = {
  wrapper: {
    display: 'grid',
    gridTemplateColumns: '1fr 280px',
    gap: 16,
    alignItems: 'start',
  },
  imgCard: {
    background: 'var(--surface)',
    borderRadius: 'var(--radius)',
    overflow: 'hidden',
    border: '1px solid var(--border)',
  },
  imgHeader: {
    padding: '10px 16px',
    borderBottom: '1px solid var(--border)',
    fontSize: 13,
    fontWeight: 600,
    color: 'var(--muted)',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  dlBtn: {
    fontSize: 12,
    background: 'var(--accent)',
    color: '#fff',
    borderRadius: 6,
    padding: '4px 12px',
    fontFamily: 'inherit',
    cursor: 'pointer',
    border: 'none',
    fontWeight: 500,
  },
  img: { width: '100%', height: 'auto', display: 'block', maxHeight: 500, objectFit: 'contain' },
  spotsCard: {
    background: 'var(--surface)',
    borderRadius: 'var(--radius)',
    border: '1px solid var(--border)',
    overflow: 'hidden',
  },
  spotsHeader: {
    padding: '10px 16px',
    borderBottom: '1px solid var(--border)',
    fontSize: 13,
    fontWeight: 600,
    color: 'var(--muted)',
  },
  spotsList: { maxHeight: 460, overflowY: 'auto', padding: '8px 0' },
  spotRow: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: '7px 16px',
    fontSize: 13,
    borderBottom: '1px solid rgba(255,255,255,0.04)',
  },
  spotId: { fontWeight: 600, fontSize: 13 },
  badge: {
    fontSize: 11,
    fontWeight: 600,
    borderRadius: 99,
    padding: '2px 10px',
  },
  confBar: {
    height: 4,
    borderRadius: 2,
    background: 'var(--border)',
    width: 60,
    overflow: 'hidden',
  },
  searchInput: {
    width: '100%',
    background: 'var(--surface2)',
    border: '1px solid var(--border)',
    borderRadius: 6,
    color: 'var(--text)',
    fontSize: 13,
    padding: '6px 12px',
    fontFamily: 'inherit',
    outline: 'none',
  }
}

function SpotRow({ spot }) {
  const occupied = spot.status === 'occupied'
  const color = occupied ? 'var(--red)' : 'var(--green)'
  return (
    <div style={styles.spotRow}>
      <span style={styles.spotId}>{spot.id}</span>
      <div style={styles.confBar}>
        <div style={{ width: `${Math.round(spot.confidence * 100)}%`, height: '100%', background: color, borderRadius: 2 }} />
      </div>
      <span style={{ ...styles.badge, background: color + '22', color }}>
        {occupied ? 'Occupied' : 'Free'}
      </span>
    </div>
  )
}

export default function ResultPanel({ data }) {
  const [filter, setFilter] = useState('all')
  const [search, setSearch] = useState('')

  const imageUrl = data.image_url.startsWith('http')
    ? data.image_url
    : `${API_BASE}${data.image_url}`

  const filtered = data.spots.filter(s => {
    if (filter !== 'all' && s.status !== filter) return false
    if (search && !s.id.toLowerCase().includes(search.toLowerCase())) return false
    return true
  })

  return (
    <div style={styles.wrapper}>
      {/* Annotated image */}
      <div style={styles.imgCard}>
        <div style={styles.imgHeader}>
          <span>Annotated Output</span>
          <a href={imageUrl} download style={{ textDecoration: 'none' }}>
            <button style={styles.dlBtn}>⬇ Download</button>
          </a>
        </div>
        <img src={imageUrl} alt="annotated parking lot" style={styles.img} />
      </div>

      {/* Spots list */}
      <div style={styles.spotsCard}>
        <div style={styles.spotsHeader}>
          Detected Spots ({data.total_spots})
        </div>

        {/* Filter tabs */}
        <div style={{ display: 'flex', gap: 0, borderBottom: '1px solid var(--border)' }}>
          {['all', 'free', 'occupied'].map(f => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              style={{
                flex: 1, padding: '8px 4px', fontSize: 12, fontWeight: 600,
                background: 'none', color: filter === f ? 'var(--accent)' : 'var(--muted)',
                borderBottom: filter === f ? '2px solid var(--accent)' : '2px solid transparent',
                textTransform: 'capitalize', transition: 'color 0.15s',
                fontFamily: 'inherit',
              }}
            >
              {f}
            </button>
          ))}
        </div>

        {/* Search */}
        <div style={{ padding: '8px 12px' }}>
          <input
            style={styles.searchInput}
            placeholder="Search spot ID…"
            value={search}
            onChange={e => setSearch(e.target.value)}
          />
        </div>

        <div style={styles.spotsList}>
          {filtered.length === 0
            ? <div style={{ padding: '20px', textAlign: 'center', color: 'var(--muted)', fontSize: 13 }}>No spots match.</div>
            : filtered.map(s => <SpotRow key={s.id} spot={s} />)
          }
        </div>
      </div>
    </div>
  )
}
