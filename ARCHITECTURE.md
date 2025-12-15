# Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Browser                              │
│                    http://localhost:3000                     │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ User Interaction
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   React Frontend (Vite)                      │
│                      Port: 3000                              │
├──────────────────────────────────────────────────────────────┤
│  Components:                                                 │
│  ├── App.jsx (Router)                                        │
│  ├── Dashboard.jsx                                           │
│  ├── StrategyAnalysis.jsx                                    │
│  └── DrawdownChart.jsx                                       │
│                                                              │
│  Routing:                                                    │
│  ├── / → Dashboard                                           │
│  └── /strategy-analysis → Strategy Analysis                 │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ HTTP Requests
                           │ (Proxied by Vite)
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   Flask REST API                             │
│                      Port: 5000                              │
├──────────────────────────────────────────────────────────────┤
│  Endpoints:                                                  │
│  ├── GET /api/dashboard                                      │
│  │   └── Returns: results, top_performers, aggregate_stats  │
│  │                                                           │
│  └── GET /api/strategy-analysis                             │
│      └── Returns: analysis_data                             │
│                                                              │
│  CORS: Enabled for cross-origin requests                    │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ Data Processing
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    Business Logic                            │
│                      (utils.py)                              │
├──────────────────────────────────────────────────────────────┤
│  Functions:                                                  │
│  ├── generate_output()                                       │
│  ├── analyze_all_stocks()                                    │
│  ├── calculate_average_volumes()                             │
│  └── ... (all trading logic)                                │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ Read/Write
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                      Data Layer                              │
├──────────────────────────────────────────────────────────────┤
│  ├── stock_data/Data/     (CSV files)                       │
│  └── output/results.json  (Analysis results)                │
└──────────────────────────────────────────────────────────────┘
```

## Request Flow Example

### Dashboard Page Load

```
1. User visits http://localhost:3000
   ↓
2. React Router loads Dashboard.jsx
   ↓
3. useEffect hook triggers on mount
   ↓
4. fetch('/api/dashboard') called
   ↓
5. Vite proxy forwards to http://localhost:5000/api/dashboard
   ↓
6. Flask receives request
   ↓
7. generate_output() and analyze_all_stocks() called
   ↓
8. Data processed from stock_data/Data/
   ↓
9. Results saved to output/results.json
   ↓
10. JSON response sent back to React
    ↓
11. React updates state with data
    ↓
12. Components re-render with new data
    ↓
13. User sees populated dashboard
```

## Data Flow

```
CSV Files → utils.py → Flask API → JSON → React → UI
   ↑                                              ↓
   └──────────── User Actions ───────────────────┘
```

## Technology Stack Layers

```
┌─────────────────────────────────────────┐
│         Presentation Layer              │
│  React Components + CSS                 │
│  (Dashboard, Strategy Analysis, Chart)  │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│         Application Layer               │
│  React Hooks (useState, useEffect)      │
│  React Router (Navigation)              │
│  Chart.js (Visualization)               │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│         API Layer                       │
│  Flask REST API                         │
│  CORS Middleware                        │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│         Business Logic Layer            │
│  Trading Strategy Implementation        │
│  Data Analysis & Processing             │
│  (utils.py)                             │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│         Data Layer                      │
│  CSV Files (Stock Data)                 │
│  JSON Files (Results)                   │
└─────────────────────────────────────────┘
```

## Development vs Production

### Development Mode (Current)
```
React Dev Server (3000) ──proxy──> Flask Dev Server (5000)
     ↓                                    ↓
  Hot Reload                         Auto Reload
  Source Maps                        Debug Mode
```

### Production Mode (Future)
```
Static Files (build/) ──> Web Server (Nginx/Apache)
                              ↓
                         Flask API (Gunicorn/uWSGI)
                              ↓
                         Database (Optional)
```

## File Organization

```
stock_analyzer/
│
├── Backend (Python)
│   ├── app.py              # Flask API server
│   ├── utils.py            # Business logic
│   ├── stock_data/         # Data source
│   └── output/             # Results
│
├── Frontend (React)
│   └── client/
│       ├── src/
│       │   ├── main.jsx           # Entry point
│       │   ├── App.jsx            # Root component
│       │   ├── App.css            # Global styles
│       │   ├── pages/             # Page components
│       │   └── components/        # Reusable components
│       ├── index.html             # HTML template
│       ├── package.json           # Dependencies
│       └── vite.config.js         # Build config
│
└── Documentation
    ├── README_REACT.md            # Setup guide
    ├── CONVERSION_SUMMARY.md      # What changed
    └── ARCHITECTURE.md            # This file
```

## Communication Protocol

### API Request Format
```javascript
// Frontend makes request
fetch('/api/dashboard')
  .then(res => res.json())
  .then(data => {
    // data.success: boolean
    // data.data: { results, top_performers, aggregate_stats }
    // data.error: string (if success = false)
  })
```

### API Response Format
```json
{
  "success": true,
  "data": {
    "results": { ... },
    "top_performers": [ ... ],
    "aggregate_stats": { ... }
  }
}
```

## State Management

```
Component State (useState)
    ↓
  Data Fetching (useEffect)
    ↓
  API Call (fetch)
    ↓
  State Update
    ↓
  Re-render
```

## Build Process

### Development
```
npm run dev → Vite Dev Server → Hot Module Replacement
```

### Production
```
npm run build → Vite Build → Optimized Static Files
                    ↓
                dist/
                ├── index.html
                ├── assets/
                │   ├── index-[hash].js
                │   └── index-[hash].css
                └── ...
```
