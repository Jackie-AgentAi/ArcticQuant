import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import { Trading } from './pages/Trading';
import Backtest from './pages/Backtest';
import AISignals from './pages/AISignals';
import Settings from './pages/Settings';
import DataSync from './pages/DataSync';
import './App.css';

const App: React.FC = () => {
  return (
    <Router>
      <div className="app-container">
        <aside className="sidebar">
          <div className="sidebar__logo">
            <span className="logo-icon">❄️</span>
            <span className="logo-text">ArcticQuant</span>
          </div>
          <nav className="sidebar__nav">
            <Link to="/" className="nav-item">仪表盘</Link>
            <Link to="/trading" className="nav-item">看盘交易</Link>
            <Link to="/ai-signals" className="nav-item">AI 信号</Link>
            <Link to="/backtest" className="nav-item">策略回测</Link>
            <Link to="/data-sync" className="nav-item">数据同步</Link>
            <Link to="/settings" className="nav-item">系统设置</Link>
          </nav>
        </aside>
        
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/trading" element={<Trading />} />
            <Route path="/ai-signals" element={<AISignals />} />
            <Route path="/backtest" element={<Backtest />} />
            <Route path="/data-sync" element={<DataSync />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
};

export default App;
