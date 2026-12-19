
import { useState } from 'react'
import API from '../services/api'

function Deposit() {
  const [accountNumber, setAccountNumber] = useState('')
  const [amount, setAmount] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(null)

  const handleDeposit = async (e) => {
    e.preventDefault()

    setError('')
    setSuccess(null)

    if (!accountNumber.trim() || !amount || Number(amount) <= 0) {
      setError('Please enter a valid account number and amount.')
      return
    }

    try {
      setLoading(true)

      const response = await API.post(
        `/admin/deposit/${accountNumber.trim()}`,
        {
          account_number: accountNumber.trim(),
          amount: Number(amount)
        }
      )

      setSuccess(response.data)
      setAccountNumber('')
      setAmount('')
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Deposit failed. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="main-content">
      <div className="topbar">
        <div>
          <h2>Deposit Money</h2>
          <p>Deposit money into a customer bank account</p>
        </div>
      </div>

      <section className="content-card">
        <h2>New Deposit</h2>

        <form onSubmit={handleDeposit}>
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
            <label>Deposit Amount (₹)</label>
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
            {loading ? 'Processing...' : 'Deposit Money'}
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
            <p>Deposit Amount: ₹{success.deposit_amount}</p>
            <h3>New Balance: ₹{success.new_balance}</h3>
          </div>
        )}
      </section>
    </main>
  )
}

export default Deposit
