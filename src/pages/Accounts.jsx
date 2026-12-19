
import { useState, useEffect } from 'react'
import API from '../services/api'

function Accounts() {
  const [accounts, setAccounts] = useState([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // Fetch accounts from backend
  const fetchAccounts = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await API.get('/admin/accounts')
      setAccounts(response.data)
    } catch (err) {
      console.error(err)
      setError(
        err.response?.data?.detail || 'Unable to load accounts.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchAccounts()
  }, [])

  // Search accounts
  const filteredAccounts = accounts.filter((account) =>
    account.account_number?.toLowerCase().includes(search.toLowerCase()) ||
    String(account.customer_id).toLowerCase().includes(search.toLowerCase())
  )

  return (
    <main className="main-content">

      <div className="topbar">
        <div>
          <h2>Bank Accounts</h2>
          <p>Manage all bank accounts</p>
        </div>
      </div>

      {error && (
        <p style={{ color: 'red' }}>{error}</p>
      )}

      <section className="content-card">
        <h2>Account List ({accounts.length})</h2>

        <input
          type="text"
          placeholder="Search account number or customer ID..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="search-input"
        />

        {loading ? (
          <p>Loading accounts...</p>
        ) : (
          <>
            <table>
              <thead>
                <tr>
                  <th>Account Number</th>
                  <th>Customer ID</th>
                  <th>Opening Balance</th>
                  <th>Current Balance</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                {filteredAccounts.map((account) => (
                  <tr key={account._id}>
                    <td>{account.account_number}</td>
                    <td>{account.customer_id}</td>
                    <td>₹{account.opening_balance}</td>
                    <td>₹{account.balance}</td>
                    <td className="success">{account.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            {filteredAccounts.length === 0 && (
              <p>No accounts found.</p>
            )}
          </>
        )}
      </section>

    </main>
  )
}

export default Accounts
