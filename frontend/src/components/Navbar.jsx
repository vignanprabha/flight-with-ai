import React from 'react'
import { Link, NavLink } from 'react-router-dom'

export default function Navbar() {
  return (
    <div className="nav">
      <div className="inner">
        <Link to="/" className="brand">
          <img src="/static/logo.svg" alt="Logo" width="28" height="28" />
          <span>Flight with AI</span>
        </Link>
        <div>
          <NavLink to="/" style={{marginRight: 16}}>Home</NavLink>
          <NavLink to="/leaderboards">Leaderboards</NavLink>
        </div>
      </div>
    </div>
  )
}
