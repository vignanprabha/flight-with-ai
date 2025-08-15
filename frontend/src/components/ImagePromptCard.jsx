import React from 'react'

export default function ImagePromptCard({ image, value, onChange }) {
  return (
    <div className="card">
      <div className="row" style={{alignItems:'center', justifyContent:'space-between'}}>
        <span className="badge">Image {image.position}</span>
      </div>
      <div style={{marginTop:12}}>
        <img className="responsive" src={image.image_url} alt={`Image ${image.position}`} />
      </div>
      <div style={{marginTop:12}}>
        <label>Write your prompt (max 300 chars)</label>
        <textarea
          rows={4}
          maxLength={300}
          value={value}
          onChange={e => onChange(image.image_id, e.target.value)}
          placeholder="Describe the image as if you were prompting an AI..."
        />
      </div>
    </div>
  )
}
