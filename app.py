from flask import Flask, jsonify
from flask_cors import CORS
from utils import generate_output, analyze_all_stocks, calculate_average_volumes
import os
import json

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})  # Enable CORS for all API routes

@app.route("/api/test")
def test():
    """Test endpoint to verify server is working"""
    return jsonify({"status": "ok", "message": "Flask server is running"})

@app.route("/api/dashboard")
def get_dashboard_data():
    """API endpoint for dashboard data"""
    try:
        # Generate and analyze fresh stock data
        results = generate_output("stock_data/Data")
        all_data = analyze_all_stocks("stock_data/Data")

        # Load results
        analysis_data = {}
        results_path = "output/results.json"
        if os.path.exists(results_path):
            with open(results_path, "r", encoding='utf-8') as f:
                analysis_data = json.load(f)
            
            # Sort by P/L for top performers
            sorted_stocks = sorted(
                analysis_data.items(), 
                key=lambda x: x[1].get('p_l', -999999), 
                reverse=True
            )
            top_performers = [
                {"name": name, **stats} for name, stats in sorted_stocks[:3]
            ]
            
            # Calculate aggregate statistics
            total_capital = sum([s.get('initial_capital', 0) for s in analysis_data.values() if 'initial_capital' in s])
            total_final = sum([s.get('final_capital', 0) for s in analysis_data.values() if 'final_capital' in s])
            total_trades = sum([s.get('trades', 0) for s in analysis_data.values()])
            total_winning = sum([s.get('winning_trades', 0) for s in analysis_data.values()])
            total_losing = sum([s.get('losing_trades', 0) for s in analysis_data.values()])
            
            aggregate_stats = {
                'total_capital': total_capital,
                'total_final': total_final,
                'total_return': total_final - total_capital,
                'avg_roi': ((total_final - total_capital) / total_capital * 100) if total_capital > 0 else 0,
                'total_trades': total_trades,
                'total_winning': total_winning,
                'total_losing': total_losing,
                'overall_win_rate': (total_winning / total_trades * 100) if total_trades > 0 else 0
            }
        else:
            top_performers = []
            aggregate_stats = {}

        return jsonify({
            'success': True,
            'data': {
                'all_data': all_data,
                'results': results,
                'analysis_data': analysis_data,
                'top_performers': top_performers,
                'aggregate_stats': aggregate_stats
            }
        })

    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route("/api/strategy-analysis")
def get_strategy_analysis():
    """API endpoint for strategy analysis data"""
    try:
        results_path = "output/results.json"
        if os.path.exists(results_path):
            with open(results_path, "r", encoding='utf-8') as f:
                analysis_data = json.load(f)
        else:
            analysis_data = {}
        
        return jsonify({
            'success': True,
            'data': {
                'analysis_data': analysis_data
            }
        })
    except Exception as e:
        print(f"[ERROR] Strategy analysis failed: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == "__main__":
    print("=== AlgoTrade Pro API Server Starting ===")
    print("API Server: http://127.0.0.1:5000")
    print("Dashboard API: http://127.0.0.1:5000/api/dashboard")
    print("Strategy Analysis API: http://127.0.0.1:5000/api/strategy-analysis")
    app.run(debug=True, port=5000)
