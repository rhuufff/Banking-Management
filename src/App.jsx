import './App.css'
import {
  BrowserRouter,
  Routes,
  Route,
  Link
} from 'react-router-dom'

import Customers from './pages/Customers'
import Accounts from './pages/Accounts'
import Deposit from './pages/Deposit'
import Withdrawal from './pages/Withdrawal'
import Transactions from './pages/Transactions'
import Dashboard from './pages/Dashboard'
import Login from './pages/Login'

function Sidebar() {
  return (
    <aside className="sidebar">
      <h2>🏦 BankPro</h2>

      <p className="menu-title">MAIN MENU</p>

      <nav>
        <Link to="/dashboard">▦ Dashboard</Link>
        <Link to="/customers">👥 Customers</Link>
        <Link to="/accounts">🏦 Accounts</Link>
        <Link to="/deposit">💰 Deposit</Link>
        <Link to="/withdrawal">💸 Withdrawal</Link>
        <Link to="/transactions">📋 Transactions</Link>
      </nav>

      <div className="sidebar-bottom">
        <a href="#">⚙ Settings</a>
        <a href="#">↪ Logout</a>
      </div>
    </aside>
  )
}

function App() {
  return (
    <BrowserRouter>
      <div className="dashboard">
        <Sidebar />

        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<Dashboard />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/customers" element={<Customers />} />
          <Route path="/accounts" element={<Accounts />} />
          <Route path="/deposit" element={<Deposit />} />
          <Route path="/withdrawal" element={<Withdrawal />} />
          <Route path="/transactions" element={<Transactions />} />
          <Route path="*" element={<h2>Page Not Found</h2>} />
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App
