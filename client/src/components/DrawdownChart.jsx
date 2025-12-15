import React, { useEffect, useRef } from 'react'
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

function DrawdownChart({ data }) {
    const chartRef = useRef(null)
    const chartInstance = useRef(null)

    useEffect(() => {
        if (!data || !chartRef.current) return

        const ctx = chartRef.current.getContext('2d')
        const labels = Array.from({ length: data.length }, (_, i) => i + 1)

        // Destroy previous chart instance if it exists
        if (chartInstance.current) {
            chartInstance.current.destroy()
        }

        chartInstance.current = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Drawdown',
                    data: data,
                    borderColor: '#da3633',
                    backgroundColor: 'rgba(218, 54, 51, 0.2)',
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: { display: false },
                    y: {
                        grid: { color: '#30363d' },
                        ticks: { color: '#8b949e' }
                    }
                }
            }
        })

        return () => {
            if (chartInstance.current) {
                chartInstance.current.destroy()
            }
        }
    }, [data])

    return (
        <div className="chart-container" style={{ height: '400px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <canvas ref={chartRef}></canvas>
        </div>
    )
}

export default DrawdownChart
