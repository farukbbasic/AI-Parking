import { useRef, useState } from 'react'

const styles = {
  zone: {
    border: '2px dashed var(--border)',
    borderRadius: 'var(--radius)',
    padding: '48px 32px',
    textAlign: 'center',
    cursor: 'pointer',
    transition: 'border-color 0.2s, background 0.2s',
    background: 'var(--surface)',
    outline: 'none',
  },
  zoneActive: {
    borderColor: 'var(--accent)',
    background: 'rgba(59,130,246,0.07)',
  },
  icon: { fontSize: 48, lineHeight: 1, marginBottom: 12 },
  title: { fontWeight: 600, fontSize: 18, marginBottom: 6 },
  sub: { color: 'var(--muted)', fontSize: 14 },
  input: { display: 'none' },
  preview: {
    width: '100%',
    borderRadius: 'var(--radius)',
    overflow: 'hidden',
    position: 'relative',
  },
  previewImg: {
    width: '100%',
    height: 'auto',
    display: 'block',
    objectFit: 'contain',
    maxHeight: 400,
  },
  previewOverlay: {
    position: 'absolute',
    bottom: 0, left: 0, right: 0,
    background: 'linear-gradient(transparent, rgba(0,0,0,0.7))',
    padding: '16px 12px 8px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  previewName: { fontSize: 13, color: '#fff', fontWeight: 500 },
  changeBtn: {
    fontSize: 12,
    background: 'rgba(255,255,255,0.15)',
    color: '#fff',
    borderRadius: 6,
    padding: '4px 10px',
    fontFamily: 'inherit',
    cursor: 'pointer',
    border: 'none',
    backdropFilter: 'blur(4px)',
  },
}

export default function DropZone({ onFile }) {
  const inputRef = useRef()
  const [dragging, setDragging] = useState(false)
  const [preview, setPreview] = useState(null)
  const [fileName, setFileName] = useState('')

  function handleFile(file) {
    if (!file || !file.type.startsWith('image/')) return
    setFileName(file.name)
    setPreview(URL.createObjectURL(file))
    onFile(file)
  }

  function onDrop(e) {
    e.preventDefault()
    setDragging(false)
    handleFile(e.dataTransfer.files[0])
  }

  function onDragOver(e) { e.preventDefault(); setDragging(true) }
  function onDragLeave()  { setDragging(false) }

  return (
    <div>
      {preview ? (
        <div style={styles.preview}>
          <img src={preview} alt="preview" style={styles.previewImg} />
          <div style={styles.previewOverlay}>
            <span style={styles.previewName}>{fileName}</span>
            <button style={styles.changeBtn} onClick={() => inputRef.current.click()}>
              Change image
            </button>
          </div>
        </div>
      ) : (
        <div
          style={{ ...styles.zone, ...(dragging ? styles.zoneActive : {}) }}
          onClick={() => inputRef.current.click()}
          onDrop={onDrop}
          onDragOver={onDragOver}
          onDragLeave={onDragLeave}
          tabIndex={0}
          onKeyDown={e => e.key === 'Enter' && inputRef.current.click()}
        >
          <div style={styles.icon}>🅿️</div>
          <div style={styles.title}>Drop a parking lot image here</div>
          <div style={styles.sub}>or click to browse — JPEG / PNG</div>
        </div>
      )}
      <input
        ref={inputRef}
        type="file"
        accept="image/jpeg,image/png"
        style={styles.input}
        onChange={e => handleFile(e.target.files[0])}
      />
    </div>
  )
}
