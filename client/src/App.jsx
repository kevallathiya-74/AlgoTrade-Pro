import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import StrategyAnalysis from './pages/StrategyAnalysis'
import './App.css'

function App() {
    return (
        <Router>
            <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/strategy-analysis" element={<StrategyAnalysis />} />
            </Routes>
        </Router>
    )
}

export default App
