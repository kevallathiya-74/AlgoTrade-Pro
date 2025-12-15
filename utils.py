import os
import json
import pandas as pd
import numpy as np
from datetime import datetime

def load_latest_30_days_data(folder_path):
    """Load all CSV files from the data folder"""
    all_data = []
    if not os.path.exists(folder_path):
        return []
        
    for file in os.listdir(folder_path):
        if file.endswith(".csv") and file not in ["stock_model.py", "check_model_accuracy.py"]:
            try:
                file_path = os.path.join(folder_path, file)
                df = pd.read_csv(file_path)
                
                # Handle different CSV formats - map column names
                if df.shape[1] >= 6:
                    # Check if columns already have proper names
                    if 'Date' in df.columns or 'date' in df.columns:
                        # Rename to standard format
                        column_mapping = {
                            'Date': 'Date',
                            'date': 'Date',
                            'Open Price': 'Open',
                            'open': 'Open',
                            'High Price': 'High',
                            'high': 'High',
                            'Low Price': 'Low',
                            'low': 'Low',
                            'Close Price': 'Close',
                            'close': 'Close',
                            'Volume': 'Volume',
                            'volume': 'Volume'
                        }
                        df = df.rename(columns=column_mapping)
                    else:
                        # No headers, assign standard names
                        df.columns = ["Date", "Open", "High", "Low", "Close", "Volume"] + list(df.columns[6:])
                    
                    # Select only required columns
                    df = df[["Date", "Open", "High", "Low", "Close", "Volume"]]
                else:
                    continue

                df["Date"] = pd.to_datetime(df["Date"], errors='coerce')
                df = df.dropna(subset=["Date"])
                
                # Convert numeric columns
                cols = ["Open", "High", "Low", "Close", "Volume"]
                df[cols] = df[cols].apply(pd.to_numeric, errors='coerce')
                df = df.dropna()
                
                df = df.sort_values("Date").reset_index(drop=True)
                all_data.append((file, df))
            except Exception as e:
                print(f"Warning: Error reading {file}: {str(e)}")
    return all_data


def backtest_ma_crossover_strategy(df, initial_capital=100000, stop_loss_pct=2.0, position_size_pct=100):
    """
    Comprehensive backtesting engine for Moving Average Crossover Strategy
    
    Parameters:
    - df: DataFrame with OHLCV data
    - initial_capital: Starting capital in INR
    - stop_loss_pct: Stop loss percentage (default 2%)
    - position_size_pct: Percentage of capital to use per trade (default 100%)
    
    Returns:
    - Dictionary with comprehensive backtest results
    """
    
    # Calculate Moving Averages
    df = df.copy()
    df['SMA20'] = df['Close'].rolling(window=20).mean()
    df['SMA30'] = df['Close'].rolling(window=30).mean()
    
    # Generate Signals
    df['Signal'] = 0
    df.loc[(df['SMA20'] > df['SMA30']) & (df['SMA20'].shift(1) <= df['SMA30'].shift(1)), 'Signal'] = 1  # Buy
    df.loc[(df['SMA20'] < df['SMA30']) & (df['SMA20'].shift(1) >= df['SMA30'].shift(1)), 'Signal'] = -1  # Sell
    
    # Backtesting variables
    capital = initial_capital
    position = 0  # Number of shares held
    entry_price = 0
    trades = []
    equity_curve = []
    
    # Track metrics
    winning_trades = 0
    losing_trades = 0
    total_profit = 0
    total_loss = 0
    
    for i in range(len(df)):
        row = df.iloc[i]
        current_price = row['Close']
        signal = row['Signal']
        
        # Check stop loss if in position
        if position > 0 and entry_price > 0:
            loss_pct = ((current_price - entry_price) / entry_price) * 100
            if loss_pct <= -stop_loss_pct:
                # Stop loss triggered
                exit_value = position * current_price
                pnl = exit_value - (position * entry_price)
                
                trades.append({
                    'entry_date': entry_date,
                    'exit_date': row['Date'],
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'shares': position,
                    'pnl': pnl,
                    'pnl_pct': loss_pct,
                    'exit_reason': 'STOP_LOSS'
                })
                
                capital += exit_value
                if pnl < 0:
                    losing_trades += 1
                    total_loss += abs(pnl)
                else:
                    winning_trades += 1
                    total_profit += pnl
                    
                position = 0
                entry_price = 0
        
        # Buy Signal
        if signal == 1 and position == 0 and not pd.isna(row['SMA20']) and not pd.isna(row['SMA30']):
            # Calculate position size
            invest_amount = capital * (position_size_pct / 100)
            shares_to_buy = int(invest_amount / current_price)
            
            if shares_to_buy > 0:
                position = shares_to_buy
                entry_price = current_price
                entry_date = row['Date']
                capital -= (shares_to_buy * current_price)
        
        # Sell Signal
        elif signal == -1 and position > 0:
            exit_value = position * current_price
            pnl = exit_value - (position * entry_price)
            pnl_pct = ((current_price - entry_price) / entry_price) * 100
            
            trades.append({
                'entry_date': entry_date,
                'exit_date': row['Date'],
                'entry_price': entry_price,
                'exit_price': current_price,
                'shares': position,
                'pnl': pnl,
                'pnl_pct': pnl_pct,
                'exit_reason': 'SIGNAL'
            })
            
            capital += exit_value
            
            if pnl > 0:
                winning_trades += 1
                total_profit += pnl
            else:
                losing_trades += 1
                total_loss += abs(pnl)
            
            position = 0
            entry_price = 0
        
        # Calculate current equity
        current_equity = capital + (position * current_price if position > 0 else 0)
        equity_curve.append(current_equity)
    
    # Close any open position at the end
    if position > 0:
        final_price = df.iloc[-1]['Close']
        exit_value = position * final_price
        pnl = exit_value - (position * entry_price)
        pnl_pct = ((final_price - entry_price) / entry_price) * 100
        
        trades.append({
            'entry_date': entry_date,
            'exit_date': df.iloc[-1]['Date'],
            'entry_price': entry_price,
            'exit_price': final_price,
            'shares': position,
            'pnl': pnl,
            'pnl_pct': pnl_pct,
            'exit_reason': 'END_OF_DATA'
        })
        
        capital += exit_value
        
        if pnl > 0:
            winning_trades += 1
            total_profit += pnl
        else:
            losing_trades += 1
            total_loss += abs(pnl)
    
    # Calculate final metrics
    final_capital = capital
    total_return = final_capital - initial_capital
    roi = (total_return / initial_capital) * 100
    
    total_trades = len(trades)
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    
    # Drawdown calculation
    equity_series = pd.Series(equity_curve)
    cummax = equity_series.cummax()
    drawdown = equity_series - cummax
    max_drawdown = drawdown.min()
    max_drawdown_pct = (max_drawdown / cummax[drawdown.idxmin()]) * 100 if len(drawdown) > 0 else 0
    
    # Average win/loss
    avg_win = total_profit / winning_trades if winning_trades > 0 else 0
    avg_loss = total_loss / losing_trades if losing_trades > 0 else 0
    
    # Profit factor
    profit_factor = total_profit / total_loss if total_loss > 0 else float('inf')
    
    # Expectancy
    expectancy = (avg_win * (winning_trades / total_trades)) - (avg_loss * (losing_trades / total_trades)) if total_trades > 0 else 0
    
    # Convert trades to JSON-serializable format
    serializable_trades = []
    for trade in trades:
        serializable_trade = trade.copy()
        # Convert Timestamp objects to strings
        if hasattr(trade['entry_date'], 'strftime'):
            serializable_trade['entry_date'] = trade['entry_date'].strftime('%Y-%m-%d')
        if hasattr(trade['exit_date'], 'strftime'):
            serializable_trade['exit_date'] = trade['exit_date'].strftime('%Y-%m-%d')
        # Round numeric values
        serializable_trade['entry_price'] = round(trade['entry_price'], 2)
        serializable_trade['exit_price'] = round(trade['exit_price'], 2)
        serializable_trade['pnl'] = round(trade['pnl'], 2)
        serializable_trade['pnl_pct'] = round(trade['pnl_pct'], 2)
        serializable_trades.append(serializable_trade)
    
    return {
        'initial_capital': initial_capital,
        'final_capital': round(final_capital, 2),
        'total_return': round(total_return, 2),
        'roi': round(roi, 2),
        'total_trades': total_trades,
        'winning_trades': winning_trades,
        'losing_trades': losing_trades,
        'win_rate': round(win_rate, 2),
        'avg_win': round(avg_win, 2),
        'avg_loss': round(avg_loss, 2),
        'profit_factor': round(profit_factor, 2) if profit_factor != float('inf') else 0,
        'expectancy': round(expectancy, 2),
        'max_drawdown': round(max_drawdown, 2),
        'max_drawdown_pct': round(max_drawdown_pct, 2),
        'equity_curve': [round(e, 2) for e in equity_curve[-60:]],  # Last 60 points
        'trades': serializable_trades,
        'capital_usage': round((initial_capital / initial_capital) * 100, 2)
    }


def analyze_stock(df):
    """Enhanced stock analysis with comprehensive backtesting"""
    try:
        # Basic statistics
        highest = df["High"].max()
        lowest = df["Low"].min()
        avg_volume = df["Volume"].mean()
        volatility_std = df["High"].std()
        volatility = "High" if volatility_std > 20 else "Moderate" if volatility_std > 10 else "Low"
        
        # Run backtest
        backtest_results = backtest_ma_crossover_strategy(df)
        
        # Calculate signals for latest signal
        df_signals = df.copy()
        df_signals['SMA20'] = df_signals['Close'].rolling(window=20).mean()
        df_signals['SMA30'] = df_signals['Close'].rolling(window=30).mean()
        df_signals['Signal'] = 0
        df_signals.loc[(df_signals['SMA20'] > df_signals['SMA30']) & 
                       (df_signals['SMA20'].shift(1) <= df_signals['SMA30'].shift(1)), 'Signal'] = 1
        df_signals.loc[(df_signals['SMA20'] < df_signals['SMA30']) & 
                       (df_signals['SMA20'].shift(1) >= df_signals['SMA30'].shift(1)), 'Signal'] = -1
        
        latest_signal = int(df_signals["Signal"].iloc[-1]) if not df_signals["Signal"].isnull().all() else 0
        
        # Drawdown from equity curve
        df_dd = df.copy()
        if 'Date' in df_dd.columns:
            df_dd['Date'] = pd.to_datetime(df_dd['Date'])
            df_dd.set_index('Date', inplace=True)
        
        df_dd['CumMax'] = df_dd['Close'].cummax()
        df_dd['Drawdown'] = df_dd['Close'] - df_dd['CumMax']
        df_dd['Drawdown_Pct'] = (df_dd['Drawdown'] / df_dd['CumMax']) * 100
        
        try:
            idx_max_dd = df_dd['Drawdown'].idxmin()
            max_dd_date = idx_max_dd.strftime('%d-%m-%Y')
            
            subset_before = df_dd.loc[:idx_max_dd]
            peak_date = subset_before[subset_before['Drawdown'] == 0].index.max()
            down_start_date = peak_date.strftime('%d-%m-%Y') if pd.notna(peak_date) else "N/A"
            
            subset_after = df_dd.loc[idx_max_dd:]
            recovery_points = subset_after[subset_after['Drawdown'] == 0]
            
            if not recovery_points.empty:
                recovery_date = recovery_points.index.min()
                recovery_period_days = (recovery_date - idx_max_dd).days
                recovery_date_str = recovery_date.strftime('%d-%m-%Y')
            else:
                recovery_date_str = "Not Recovered"
                recovery_period_days = (df_dd.index.max() - idx_max_dd).days
        except:
            max_dd_date = "N/A"
            down_start_date = "N/A"
            recovery_date_str = "N/A"
            recovery_period_days = 0
        
        return {
            "highest": round(highest, 2),
            "lowest": round(lowest, 2),
            "avg_volume": round(avg_volume, 2),
            "volatility": volatility,
            "p_l": backtest_results['total_return'],
            "change": backtest_results['roi'],
            "P/L": backtest_results['total_return'],
            "trades": backtest_results['total_trades'],
            "efficiency": round(backtest_results['roi'] / backtest_results['total_trades'], 2) if backtest_results['total_trades'] > 0 else 0,
            "latest_signal": latest_signal,
            "max_drawdown": backtest_results['max_drawdown'],
            "max_drawdown_pct": backtest_results['max_drawdown_pct'],
            "down_start_date": down_start_date,
            "max_down_date": max_dd_date,
            "recovery_date": recovery_date_str,
            "recovery_period": recovery_period_days,
            "drawdown_curve": df_dd['Drawdown'].tail(30).tolist(),
            # Enhanced backtest metrics
            "initial_capital": backtest_results['initial_capital'],
            "final_capital": backtest_results['final_capital'],
            "winning_trades": backtest_results['winning_trades'],
            "losing_trades": backtest_results['losing_trades'],
            "win_rate": backtest_results['win_rate'],
            "avg_win": backtest_results['avg_win'],
            "avg_loss": backtest_results['avg_loss'],
            "profit_factor": backtest_results['profit_factor'],
            "expectancy": backtest_results['expectancy'],
            "equity_curve": backtest_results['equity_curve'],
            "trade_details": backtest_results['trades'][-10:]  # Last 10 trades
        }
    except Exception as e:
        print(f"Error in analyze_stock: {e}")
        return {"error": str(e)}


def generate_output(folder_path):
    """Generate comprehensive analysis output"""
    os.makedirs("output", exist_ok=True)
    results = {}
    data_list = load_latest_30_days_data(folder_path)
    
    for filename, df in data_list:
        result = analyze_stock(df)
        results[filename.replace(".csv", "")] = result

    with open("output/results.json", "w", encoding='utf-8') as f:
        json.dump(results, f, indent=4)
    
    return results


def analyze_all_stocks(folder_path):
    """Analyze all stocks and return results"""
    output = {}
    data_list = load_latest_30_days_data(folder_path)
    
    for filename, df in data_list:
        output[filename.replace(".csv", "")] = analyze_stock(df)
    
    return output


def calculate_average_volumes(folder_path):
    """Calculate average volumes for all stocks"""
    volume_data = {}
    data_list = load_latest_30_days_data(folder_path)
    
    for filename, df in data_list:
        avg_volume = round(df['Volume'].mean(), 2)
        volume_data[filename.replace('.csv', '')] = avg_volume

    with open("output/avg_volume.json", "w", encoding='utf-8') as f:
        json.dump(volume_data, f, indent=4)

    return volume_data
