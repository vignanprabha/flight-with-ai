import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import Home from './pages/Home'
import PlayLevel from './pages/PlayLevel'
import Results from './pages/Results'
import Leaderboards from './pages/Leaderboards'
import Navbar from './components/Navbar'

export default function App() {
  return (
    <>
      <Navbar />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/play/:sessionId" element={<PlayLevel />} />
        <Route path="/results/:sessionId" element={<Results />} />
        <Route path="/leaderboards" element={<Leaderboards />} />
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </>
  )
}
