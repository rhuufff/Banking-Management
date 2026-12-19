
import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import API from '../services/api'

function Transactions() {
  const [searchParams] = useSearchParams()
  const [transactions, setTransactions] = useState([])
  const [search, setSearch] = useState(
    searchParams.get('search') || ''
  )
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchTransactions = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await API.get('/admin/transactions')
      setTransactions(response.data)
    } catch (err) {
      console.error(err)
      setError(
        err.response?.data?.detail || 'Unable to load transactions.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchTransactions()
  }, [])

  const filteredTransactions = transactions.filter((transaction) =>
    transaction.account_number?.toLowerCase().includes(search.toLowerCase()) ||
    transaction.customer_name?.toLowerCase().includes(search.toLowerCase()) ||
    transaction.transaction_type?.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <main className="main-content">
      <div className="topbar">
        <div>
          <h2>Transaction History</h2>
          <p>View all customer deposits and withdrawals</p>
        </div>

        <button onClick={fetchTransactions}>
          Refresh
        </button>
      </div>

      {error && (
        <p style={{ color: 'red' }}>{error}</p>
      )}

      <section className="content-card">
        <h2>All Transactions ({transactions.length})</h2>

        <input
          type="text"
          placeholder="Search account, customer or type..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="search-input"
        />

        {loading ? (
          <p>Loading transactions...</p>
        ) : (
          <>
            <table>
              <thead>
                <tr>
                  <th>Account Number</th>
                  <th>Customer Name</th>
                  <th>Type</th>
                  <th>Amount</th>
                  <th>Balance After</th>
                  <th>Date</th>
                </tr>
              </thead>

              <tbody>
                {filteredTransactions.map((transaction) => (
                  <tr key={transaction._id}>
                    <td>{transaction.account_number}</td>
                    <td>{transaction.customer_name}</td>

                    <td
                      style={{
                        color:
                          transaction.transaction_type === 'DEPOSIT'
                            ? 'green'
                            : 'red',
                        fontWeight: 'bold'
                      }}
                    >
                      {transaction.transaction_type}
                    </td>

                    <td>₹{transaction.amount}</td>
                    <td>₹{transaction.balance_after}</td>

                    <td>
                      {transaction.created_at
                        ? new Date(transaction.created_at).toLocaleString()
                        : '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            {filteredTransactions.length === 0 && (
              <p>No transactions found.</p>
            )}
          </>
        )}
      </section>
    </main>
  )
}

export default Transactions
