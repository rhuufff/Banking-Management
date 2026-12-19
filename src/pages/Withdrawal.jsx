import { useState } from 'react'
import API from '../services/api'

function Withdrawal() {
  const [accountNumber, setAccountNumber] = useState('')
  const [amount, setAmount] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(null)

  const handleWithdrawal = async (e) => {
    e.preventDefault()

    setError('')
    setSuccess(null)

    if (!accountNumber.trim() || !amount || Number(amount) <= 0) {
      setError('Please enter a valid account number and amount.')
      return
    }

    try {
      setLoading(true)

      const response = await API.post('/admin/withdraw', {
        account_number: accountNumber.trim(),
        amount: Number(amount)
      })

      setSuccess(response.data)
      setAccountNumber('')
      setAmount('')
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Withdrawal failed. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="main-content">
      <div className="topbar">
        <div>
          <h2>Withdraw Money</h2>
          <p>Withdraw money from a customer bank account</p>
        </div>
      </div>

      <section className="content-card">
        <h2>New Withdrawal</h2>

        <form onSubmit={handleWithdrawal}>
          <div className="form-group">
            <label>Account Number</label>
            <input
              type="text"
              placeholder="Enter account number"
              value={accountNumber}
              onChange={(e) => setAccountNumber(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label>Withdrawal Amount (₹)</label>
            <input
              type="number"
              placeholder="Enter amount"
              min="0.01"
              step="0.01"
              value={amount}
              onChange={(e) => setAmount(e.target.value)}
              required
            />
          </div>

          <button type="submit" disabled={loading}>
            {loading ? 'Processing...' : 'Withdraw Money'}
          </button>
        </form>

        {error && (
          <p style={{ color: 'red', marginTop: '15px' }}>
            {error}
          </p>
        )}

        {success && (
          <div style={{ color: 'green', marginTop: '20px' }}>
            <h3>{success.message}</h3>
            <p>Account Number: {success.account_number}</p>
            <p>Customer Name: {success.customer_name}</p>
            <p>Withdrawal Amount: ₹{success.withdrawal_amount}</p>
            <h3>New Balance: ₹{success.new_balance}</h3>
          </div>
        )}
      </section>
    </main>
  )
}

export default Withdrawal