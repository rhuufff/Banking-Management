import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import API from '../services/api'

function formatDate(dateValue) {
  if (!dateValue) return '-'

  return new Date(dateValue).toLocaleString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hour12: true
  })
}

function Dashboard() {
  const navigate = useNavigate()
  const [stats, setStats] = useState(null)
  const [transactions, setTransactions] = useState([])
  const [accounts, setAccounts] = useState([])
  const [customers, setCustomers] = useState([])
  const [accountSearch, setAccountSearch] = useState('')
  const [customerSearch, setCustomerSearch] = useState('')
  const [transactionSearch, setTransactionSearch] = useState('')
  const [lastUpdated, setLastUpdated] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchDashboard = async () => {
    try {
      setLoading(true)
      setError('')

      const [
        statsResponse,
        transactionResponse,
        accountsResponse,
        customersResponse
      ] = await Promise.all([
        API.get('/admin/dashboard/stats'),
        API.get('/admin/transactions'),
        API.get('/admin/accounts'),
        API.get('/admin/customers')
      ])

      setStats(statsResponse.data)
      setTransactions(transactionResponse.data.slice(0, 5))
      setAccounts(accountsResponse.data)
      setCustomers(customersResponse.data.slice(-5).reverse())
      setLastUpdated(new Date())
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Unable to load dashboard data.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchDashboard()

    const interval = setInterval(() => {
      fetchDashboard()
    }, 30000)

    return () => clearInterval(interval)
  }, [])

  if (loading) {
    return <main className="main-content"><h2>Loading Dashboard...</h2></main>
  }

  if (error) {
    return (
      <main className="main-content">
        <h2>Dashboard</h2>
        <p style={{ color: 'red' }}>{error}</p>
        <button onClick={fetchDashboard}>Retry</button>
      </main>
    )
  }

  const activeAccounts = accounts.filter(
    account => account.status === 'ACTIVE'
  ).length

  const inactiveAccounts = accounts.filter(
    account => account.status !== 'ACTIVE'
  ).length

  const totalAccountCount = accounts.length

  const activePercentage = totalAccountCount > 0
    ? (activeAccounts / totalAccountCount) * 100
    : 0

  const inactivePercentage = totalAccountCount > 0
    ? (inactiveAccounts / totalAccountCount) * 100
    : 0

  const cards = [
    { title: 'Total Customers', value: stats.total_customers },
    { title: 'Total Accounts', value: stats.total_accounts },
    { title: 'Total Balance', value: `₹${stats.total_balance}` },
    { title: 'Total Deposits', value: `₹${stats.total_deposits}` },
    { title: 'Total Withdrawals', value: `₹${stats.total_withdrawals}` },
    { title: 'Total Transactions', value: stats.total_transactions },
    { title: 'Deposit Count', value: stats.deposit_count },
    { title: 'Withdrawal Count', value: stats.withdrawal_count }
  ]

  const totalDeposits = Number(stats.total_deposits)
  const totalWithdrawals = Number(stats.total_withdrawals)

  const maxAmount = Math.max(totalDeposits, totalWithdrawals, 1)

  const depositWidth = (totalDeposits / maxAmount) * 100
  const withdrawalWidth = (totalWithdrawals / maxAmount) * 100

  return (
    <main className="main-content">
      <div className="topbar">
        <div>
          <h2>Admin Dashboard</h2>
          <p>Live banking statistics from MongoDB</p>
          <small>
            Last Updated: {
              lastUpdated
                ? lastUpdated.toLocaleTimeString('en-IN')
                : 'Not updated'
            }
          </small>
        </div>
        <button onClick={fetchDashboard}>Refresh</button>
      </div>

      <section className="content-card">
        <h2>Quick Account Search</h2>

        <input
          type="text"
          placeholder="Enter account number..."
          value={accountSearch}
          onChange={(e) => setAccountSearch(e.target.value)}
        />

        <button
          onClick={() => navigate('/accounts')}
          disabled={!accountSearch.trim()}
        >
          View Accounts
        </button>
      </section>

      <section className="content-card">
        <h2>Quick Customer Search</h2>

        <input
          type="text"
          placeholder="Enter customer name or email..."
          value={customerSearch}
          onChange={(e) => setCustomerSearch(e.target.value)}
        />

        <button
          onClick={() =>
            navigate(`/customers?search=${encodeURIComponent(customerSearch.trim())}`)
          }
          disabled={!customerSearch.trim()}
        >
          Search Customer
        </button>
      </section>

      <section className="content-card">
        <h2>Quick Transaction Search</h2>

        <input
          type="text"
          placeholder="Enter account number or customer name..."
          value={transactionSearch}
          onChange={(e) => setTransactionSearch(e.target.value)}
        />

        <button
          onClick={() =>
            navigate(`/transactions?search=${encodeURIComponent(transactionSearch.trim())}`)
          }
          disabled={!transactionSearch.trim()}
        >
          Search Transaction
        </button>
      </section>

      <section className="dashboard-cards">
        {cards.map((card) => (
          <div className="content-card" key={card.title}>
            <h3>{card.title}</h3>
            <h2>{card.value}</h2>
          </div>
        ))}
      </section>

      <section className="content-card transaction-summary">
        <h2>Deposit vs Withdrawal Summary</h2>

        <div className="summary-item">
          <div className="summary-heading">
            <span>Total Deposits</span>
            <strong>₹{stats.total_deposits}</strong>
          </div>
          <div className="summary-track">
            <div
              className="summary-bar deposit-bar"
              style={{ width: `${depositWidth}%` }}
            ></div>
          </div>
        </div>

        <div className="summary-item">
          <div className="summary-heading">
            <span>Total Withdrawals</span>
            <strong>₹{stats.total_withdrawals}</strong>
          </div>
          <div className="summary-track">
            <div
              className="summary-bar withdrawal-bar"
              style={{ width: `${withdrawalWidth}%` }}
            ></div>
          </div>
        </div>
      </section>

      <section className="dashboard-cards">
        <div className="content-card">
          <h3>Active Accounts</h3>
          <h2 style={{ color: 'green' }}>{activeAccounts}</h2>
        </div>

        <div className="content-card">
          <h3>Inactive Accounts</h3>
          <h2 style={{ color: 'red' }}>{inactiveAccounts}</h2>
        </div>
      </section>

      <section className="content-card account-summary">
        <h2>Account Status Overview</h2>

        <div className="summary-heading">
          <span>Active Accounts ({activeAccounts})</span>
          <strong>{activePercentage.toFixed(1)}%</strong>
        </div>

        <div className="summary-track">
          <div
            className="summary-bar deposit-bar"
            style={{ width: `${activePercentage}%` }}
          ></div>
        </div>

        <div className="summary-heading">
          <span>Inactive Accounts ({inactiveAccounts})</span>
          <strong>{inactivePercentage.toFixed(1)}%</strong>
        </div>

        <div className="summary-track">
          <div
            className="summary-bar withdrawal-bar"
            style={{ width: `${inactivePercentage}%` }}
          ></div>
        </div>
      </section>

      <section className="content-card recent-transactions">
        <div className="section-header">
          <h2>Recent Transactions</h2>

          <button onClick={() => navigate('/transactions')}>
            View All Transactions
          </button>
        </div>

        <table>
          <thead>
            <tr>
              <th>Account Number</th>
              <th>Customer Name</th>
              <th>Type</th>
              <th>Amount</th>
              <th>Date</th>
            </tr>
          </thead>

          <tbody>
            {transactions.map((transaction) => (
              <tr key={transaction._id}>
                <td>{transaction.account_number}</td>
                <td>{transaction.customer_name}</td>
                <td>
                  <span className={`status-badge ${
                    transaction.transaction_type === 'DEPOSIT'
                      ? 'deposit-status'
                      : 'withdrawal-status'
                  }`}>
                    {transaction.transaction_type}
                  </span>
                </td>
                <td>₹{transaction.amount}</td>
                <td>
                  {formatDate(transaction.created_at)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {transactions.length === 0 && <p>No transactions found.</p>}
      </section>

      <section className="content-card recent-transactions">
        <div className="section-header">
          <h2>Recent Customers</h2>

          <button onClick={() => navigate('/customers')}>
            View All Customers
          </button>
        </div>

        <table>
          <thead>
            <tr>
              <th>Customer Name</th>
              <th>Email</th>
              <th>Mobile</th>
            </tr>
          </thead>

          <tbody>
            {customers.map((customer) => (
              <tr key={customer._id}>
                <td>{customer.name}</td>
                <td>{customer.email}</td>
                <td>{customer.mobile || customer.phone || '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>

        {customers.length === 0 && <p>No customers found.</p>}
      </section>

      <section className="content-card recent-transactions">
        <div className="section-header">
          <h2>Recent Bank Accounts</h2>

          <button onClick={() => navigate('/accounts')}>
            View All Accounts
          </button>
        </div>

        <table>
          <thead>
            <tr>
              <th>Account Number</th>
              <th>Customer Name</th>
              <th>Balance</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            {accounts.slice(-5).reverse().map((account) => (
              <tr key={account._id}>
                <td>{account.account_number}</td>
                <td>{account.customer_name}</td>
                <td>₹{account.balance}</td>
                <td>
                  <span className={`status-badge ${
                    account.status === 'ACTIVE'
                      ? 'deposit-status'
                      : 'withdrawal-status'
                  }`}>
                    {account.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {accounts.length === 0 && <p>No accounts found.</p>}
      </section>
    </main>
  )
}

export default Dashboard
