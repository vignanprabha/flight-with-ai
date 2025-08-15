import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { startSession } from '../api'

export default function Home() {
  const [name, setName] = useState('')
  const [level, setLevel] = useState('easy')
  const [imageCount, setImageCount] = useState(3)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleStart = async () => {
    setError('')
    if (!name.trim()) { setError('Enter a display name'); return }
    setLoading(true)
    try {
      const data = await startSession(name.trim(), level, imageCount)
      localStorage.setItem('sessionInfo', JSON.stringify({
        sessionId: data.level_session_id,
        level: data.level,
        imageCount: data.image_count
      }))
      navigate(`/play/${data.level_session_id}`)
    } catch (e) {
      const detail = e?.response?.data?.detail || 'Failed to start session'
      setError(detail)
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <div className="container">
        <div className="card">
          <h1>Prompt Matching — Flight with AI</h1>
          <p className="small">Choose a level, select how many images to try (max 3), then write a single prompt for each image. Submit once to see your score and rank.</p>
          <div className="row" style={{marginTop:16}}>
            <div style={{flex:2}}>
              <label>Display Name</label>
              <input value={name} onChange={e=>setName(e.target.value)} maxLength={80} placeholder="e.g., AviatorAlex"/>
            </div>
            <div style={{flex:1}}>
              <label>Level</label>
              <select value={level} onChange={e=>setLevel(e.target.value)}>
                <option value="easy">Easy</option>
                <option value="medium">Medium</option>
                <option value="hard">Hard</option>
              </select>
            </div>
            <div style={{flex:1}}>
              <label>Images</label>
              <select value={imageCount} onChange={e=>setImageCount(Number(e.target.value))}>
                <option value={1}>1</option>
                <option value={2}>2</option>
                <option value={3}>3</option>
              </select>
            </div>
          </div>
          {error && <div style={{color:'#fca5a5', marginTop:12}}>{error}</div>}
          <div style={{marginTop:16}}>
            <button onClick={handleStart} disabled={loading}>{loading ? 'Starting...' : 'Start'}</button>
          </div>
        </div>

        <div className="footer">
          Tip: Use concise, descriptive phrases like “retro-futuristic jet, neon city, synthwave, dusk”.
        </div>
      </div>
    </>
  )
}
