import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getSessionStatus } from '../api'
import ScoreBar from '../components/ScoreBar'

export default function Results() {
  const { sessionId } = useParams()
  const [data, setData] = useState(null)
  const navigate = useNavigate()

  const load = async () => {
    const st = await getSessionStatus(sessionId)
    if (st.state !== 'completed') {
      navigate(`/play/${sessionId}`)
      return
    }
    setData(st)
  }

  useEffect(() => { load() }, [sessionId])

  const inferLevel = (url) => {
    if (!url) return 'easy'
    if (url.includes('/medium/')) return 'medium'
    if (url.includes('/hard/')) return 'hard'
    return 'easy'
  }

  if (!data) return <div className="container"><div className="card">Loading...</div></div>

  const level = inferLevel(data.images?.[0]?.image_url)
  const total = data.total_score ?? data.images.reduce((sum, i) => sum + (i.score || 0), 0)

  return (
    <div className="container">
      <div className="card">
        <h2>Results</h2>
        <div className="row" style={{gap:24, marginTop:12}}>
          {data.images.map(i => (
            <div key={i.image_id} style={{flex:1}}>
              <img src={i.image_url} className="responsive" />
              <div style={{marginTop:8}}>Image {i.position}: <strong>{i.score ?? 0}</strong></div>
              <div style={{marginTop:8}}><ScoreBar value={i.score || 0} max={100} /></div>
            </div>
          ))}
        </div>
        <div style={{marginTop:16}}>
          <h3>Total Score: {total}</h3>
        </div>
        <div style={{marginTop:16}}>
          <a href={`/leaderboards`}><button>View Leaderboards</button></a>
          <a href={`/leaderboards`} style={{marginLeft:10}} className="small">Go to {level} tab</a>
        </div>
      </div>
    </div>
  )
}
