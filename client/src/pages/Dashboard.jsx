import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import DrawdownChart from '../components/DrawdownChart'

function Dashboard() {
    const [activeTab, setActiveTab] = useState('summary')
    const [data, setData] = useState(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)

    useEffect(() => {
        fetchDashboardData()
    }, [])

    const fetchDashboardData = async () => {
        try {
            setLoading(true)
            const response = await fetch('http://localhost:5000/api/dashboard')
            const result = await response.json()

            if (result.success) {
                setData(result.data)
            } else {
                setError(result.error || 'Failed to load data')
            }
        } catch (err) {
            setError(err.message)
        } finally {
            setLoading(false)
        }
    }

    if (loading) {
        return (
            <div className="p-5 text-center">
                <i className="fas fa-spinner fa-spin fa-3x text-neon"></i>
                <p className="mt-3">Loading dashboard data...</p>
            </div>
        )
    }

    if (error) {
        return (
            <div className="p-5 text-center">
                <i className="fas fa-exclamation-triangle fa-3x text-danger"></i>
                <p className="mt-3 text-danger">{error}</p>
            </div>
        )
    }

    const { results = {}, top_performers = [], aggregate_stats = {} } = data || {}
    const resultsArray = Object.entries(results)
    const totalTrades = resultsArray.reduce((sum, [_, row]) => sum + (row.trades || 0), 0)

    return (
        <div>
            {/* Header */}
            <div className="dashboard-header">
                <div className="header-title">
                    <i className="fas fa-chart-line text-neon"></i>
                    AlgoTrade Pro <span className="badge badge-custom badge-risk-conservative ms-2">Multi-Stock Analysis</span>
                </div>
                <div className="header-meta">
                    Backtested: <span className="text-white">Today</span> | Status: <span className="text-neon">Live</span>
                </div>
                <div>
                    <i className="fas fa-cloud text-secondary me-3"></i>
                    <i className="fas fa-expand text-secondary"></i>
                </div>
            </div>

            {/* Navigation Tabs */}
            <ul className="nav-tabs">
                <li className="nav-item">
                    <button
                        className={`nav-link ${activeTab === 'summary' ? 'active' : ''}`}
                        onClick={() => setActiveTab('summary')}
                    >
                        Summary
                    </button>
                </li>
                <li className="nav-item">
                    <button
                        className={`nav-link ${activeTab === 'drawdown' ? 'active' : ''}`}
                        onClick={() => setActiveTab('drawdown')}
                    >
                        Drawdown Analysis
                    </button>
                </li>
                <li className="nav-item">
                    <Link className="nav-link" to="/strategy-analysis" style={{ color: '#3fb950' }}>
                        <i className="fas fa-chart-line"></i> Strategy Analysis
                    </Link>
                </li>
            </ul>

            {/* Summary Tab */}
            <div className={`tab-pane ${activeTab === 'summary' ? 'active' : ''}`}>
                {/* Overall Stats */}
                <div className="stats-strip">
                    <div className="stat-item">
                        <div className="stat-label">Total Stocks Analyzed</div>
                        <div className="stat-value text-white">{resultsArray.length}</div>
                    </div>
                    <div className="stat-item">
                        <div className="stat-label">Best Performer (ROI)</div>
                        {top_performers.length > 0 ? (
                            <div className="stat-value text-neon">
                                {top_performers[0].name} ({top_performers[0].change}%)
                            </div>
                        ) : (
                            <div className="stat-value text-secondary">N/A</div>
                        )}
                    </div>
                    <div className="stat-item">
                        <div className="stat-label">Total Trade Signals</div>
                        <div className="stat-value text-white">{totalTrades}</div>
                    </div>
                    <div className="stat-item">
                        <div className="stat-label">Portfolio Win Rate</div>
                        <div className="stat-value" style={{ color: '#3fb950' }}>
                            {aggregate_stats.overall_win_rate
                                ? `${aggregate_stats.overall_win_rate.toFixed(1)}%`
                                : 'N/A'}
                        </div>
                    </div>
                    <div className="stat-item">
                        <div className="stat-label">Portfolio ROI</div>
                        <div className={`stat-value ${aggregate_stats.avg_roi > 0 ? 'text-neon' : 'text-danger'}`}>
                            {aggregate_stats.avg_roi
                                ? `${aggregate_stats.avg_roi.toFixed(2)}%`
                                : 'N/A'}
                        </div>
                    </div>
                </div>

                <div className="content-area">
                    {/* Top Performers Cards */}
                    <h5 className="text-secondary mb-3">Top Performers Overview</h5>
                    <div className="row g-3">
                        {top_performers.map((stock, index) => (
                            <div key={index} className="col-md-4">
                                <div className="p-3" style={{ background: '#1c2128', border: '1px solid #30363d', borderRadius: '6px' }}>
                                    <div className="d-flex justify-content-between align-items-center mb-2">
                                        <h6 className="m-0 text-white">{stock.name}</h6>
                                        <span className="badge badge-custom badge-risk-conservative">Year Analysis</span>
                                    </div>
                                    <div className="d-flex justify-content-between">
                                        <div>
                                            <div className="stat-label">Profit</div>
                                            <div className="text-success fw-bold">₹{stock.p_l}</div>
                                        </div>
                                        <div>
                                            <div className="stat-label">Trades</div>
                                            <div className="text-white">{stock.trades}</div>
                                        </div>
                                        <div>
                                            <div className="stat-label">ROI</div>
                                            <div className="text-neon">{stock.change}%</div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>

                    {/* Detailed Analysis Table */}
                    <h5 className="text-secondary mt-4 mb-3">Detailed Stock Analysis</h5>
                    <div className="table-responsive">
                        <table className="custom-table">
                            <thead>
                                <tr>
                                    <th>Symbol</th>
                                    <th>Signal</th>
                                    <th>Price Range (H/L)</th>
                                    <th>Trades</th>
                                    <th>Efficiency</th>
                                    <th>P/L</th>
                                    <th>ROI (%)</th>
                                </tr>
                            </thead>
                            <tbody>
                                {resultsArray.map(([stock, result]) => (
                                    <tr key={stock}>
                                        <td>
                                            <div className="fw-bold text-white">{stock}</div>
                                            <small className="text-secondary">Vol: {result.avg_volume}</small>
                                        </td>
                                        <td>
                                            {result.latest_signal === 1 ? (
                                                <span className="badge badge-custom badge-buy">BUY</span>
                                            ) : result.latest_signal === -1 ? (
                                                <span className="badge badge-custom badge-sell">SELL</span>
                                            ) : (
                                                <span className="text-secondary">WAIT</span>
                                            )}
                                        </td>
                                        <td>
                                            <div className="text-white">{result.highest} / {result.lowest}</div>
                                        </td>
                                        <td>{result.trades}</td>
                                        <td>
                                            <div style={{ width: '100px', height: '4px', background: '#30363d', borderRadius: '2px', position: 'relative' }}>
                                                <div style={{
                                                    width: `${Math.min(Math.max(result.efficiency || 0, 0), 100)}%`,
                                                    height: '100%',
                                                    background: '#238636',
                                                    borderRadius: '2px'
                                                }}></div>
                                            </div>
                                            <small className="text-secondary">{result.efficiency}</small>
                                        </td>
                                        <td className={result['P/L'] > 0 ? 'text-success' : 'text-danger'}>
                                            {result['P/L']}
                                        </td>
                                        <td className={result.change > 0 ? 'text-neon' : 'text-danger'}>
                                            {result.change}%
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>

            {/* Drawdown Analysis Tab */}
            <div className={`tab-pane ${activeTab === 'drawdown' ? 'active' : ''}`}>
                {top_performers.length > 0 ? (
                    <>
                        {/* Drawdown Stats Strip */}
                        <div className="stats-strip">
                            <div className="stat-item">
                                <div className="stat-label">Drawdown</div>
                                <div className="stat-value text-danger">
                                    ₹{top_performers[0].max_drawdown} ({top_performers[0].max_drawdown_pct}%)
                                </div>
                            </div>
                            <div className="stat-item">
                                <div className="stat-label">Down Start Date</div>
                                <div className="stat-value text-white">{top_performers[0].down_start_date}</div>
                            </div>
                            <div className="stat-item">
                                <div className="stat-label">Max Down Date</div>
                                <div className="stat-value text-white">{top_performers[0].max_down_date}</div>
                            </div>
                            <div className="stat-item">
                                <div className="stat-label">Recovery Date</div>
                                <div className="stat-value text-white">{top_performers[0].recovery_date}</div>
                            </div>
                            <div className="stat-item">
                                <div className="stat-label">Recovery Period</div>
                                <div className="stat-value text-white">{top_performers[0].recovery_period} Days</div>
                            </div>
                        </div>

                        <div className="content-area">
                            <h5 className="text-secondary mb-3">
                                Drawdown Chart (Worst Case for {top_performers[0].name})
                            </h5>
                            <DrawdownChart data={top_performers[0].drawdown_curve} />
                        </div>
                    </>
                ) : (
                    <div className="p-5 text-center text-secondary">
                        <i className="fas fa-exclamation-circle fa-2x mb-3"></i><br />
                        No performance data available to calculate drawdown.
                    </div>
                )}
            </div>
        </div>
    )
}

export default Dashboard
