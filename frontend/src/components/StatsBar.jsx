const styles = {
  wrapper: {
    display: 'grid',
    gridTemplateColumns: 'repeat(4, 1fr)',
    gap: 12,
  },
  card: {
    background: 'var(--surface)',
    borderRadius: 'var(--radius)',
    padding: '16px 20px',
    border: '1px solid var(--border)',
    display: 'flex',
    flexDirection: 'column',
    gap: 4,
  },
  label: { fontSize: 12, color: 'var(--muted)', textTransform: 'uppercase', letterSpacing: '0.06em', fontWeight: 500 },
  value: { fontSize: 32, fontWeight: 700, lineHeight: 1.1 },
  badge: {
    display: 'inline-block',
    fontSize: 11,
    fontWeight: 600,
    borderRadius: 99,
    padding: '2px 8px',
    marginTop: 4,
  }
}

function StatCard({ label, value, color, badge }) {
  return (
    <div style={styles.card}>
      <div style={styles.label}>{label}</div>
      <div style={{ ...styles.value, color: color || 'var(--text)' }}>{value}</div>
      {badge != null && (
        <span style={{
          ...styles.badge,
          background: color ? color + '22' : 'var(--surface2)',
          color: color || 'var(--muted)',
        }}>
          {badge}
        </span>
      )}
    </div>
  )
}

export default function StatsBar({ data }) {
  const pct = data.total_spots > 0
    ? Math.round((data.occupied / data.total_spots) * 100)
    : 0

  return (
    <div style={styles.wrapper}>
      <StatCard label="Total Spots"      value={data.total_spots} />
      <StatCard label="Occupied"         value={data.occupied}    color="var(--red)"   badge={`${pct}%`} />
      <StatCard label="Available"        value={data.free}        color="var(--green)" badge={`${100 - pct}%`} />
      <StatCard label="Processing time"  value={`${data.processing_ms} ms`} />
    </div>
  )
}
