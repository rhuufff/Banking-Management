
import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import API from '../services/api'

function Customers() {
  const [searchParams] = useSearchParams()
  const [search, setSearch] = useState(
    searchParams.get('search') || ''
  )
  const [showForm, setShowForm] = useState(false)
  const [customers, setCustomers] = useState([])
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    address: '',
    password: ''
  })

  // GET: Load customers from backend
  const fetchCustomers = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await API.get('/admin/customers')
      setCustomers(response.data)
    } catch (err) {
      console.error(err)
      setError(
        err.response?.data?.detail || 'Unable to load customers.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchCustomers()
  }, [])

  // Handle form inputs
  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    })
  }

  // POST: Create customer in backend
  const handleSubmit = async (e) => {
    e.preventDefault()

    try {
      setSaving(true)
      setError('')

      await API.post('/admin/customers', formData)

      alert('Customer added successfully!')

      setFormData({
        name: '',
        email: '',
        phone: '',
        address: '',
        password: ''
      })

      setShowForm(false)

      await fetchCustomers()
    } catch (err) {
      console.error(err)

      const message =
        err.response?.data?.detail || 'Failed to add customer.'

      setError(
        typeof message === 'string'
          ? message
          : 'Please check the entered customer details.'
      )
    } finally {
      setSaving(false)
    }
  }

  // Search customers
  const filteredCustomers = customers.filter((customer) =>
    customer.name?.toLowerCase().includes(search.toLowerCase()) ||
    customer.email?.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <main className="main-content">

      <div className="topbar">
        <div>
          <h2>Customers</h2>
          <p>Manage all bank customers</p>
        </div>

        <button
          className="add-btn"
          onClick={() => setShowForm(!showForm)}
        >
          + Add Customer
        </button>
      </div>

      {error && (
        <p style={{ color: 'red', marginBottom: '15px' }}>
          {error}
        </p>
      )}

      {/* Add Customer Form */}
      {showForm && (
        <section className="content-card">
          <h2>Add New Customer</h2>

          <form onSubmit={handleSubmit} className="customer-form">

            <input
              type="text"
              name="name"
              placeholder="Customer Name"
              value={formData.name}
              onChange={handleChange}
              minLength={2}
              required
            />

            <input
              type="email"
              name="email"
              placeholder="Email Address"
              value={formData.email}
              onChange={handleChange}
              required
            />

            <input
              type="tel"
              name="phone"
              placeholder="Phone Number"
              value={formData.phone}
              onChange={handleChange}
              pattern="[0-9]{10}"
              maxLength="10"
              required
            />

            <input
              type="text"
              name="address"
              placeholder="Address"
              value={formData.address}
              onChange={handleChange}
              required
            />

            <input
              type="password"
              name="password"
              placeholder="Customer Password (minimum 8 characters)"
              value={formData.password}
              onChange={handleChange}
              minLength={8}
              required
            />

            <div className="form-actions">
              <button
                type="submit"
                className="add-btn"
                disabled={saving}
              >
                {saving ? 'Saving...' : 'Save Customer'}
              </button>

              <button
                type="button"
                className="cancel-btn"
                onClick={() => setShowForm(false)}
                disabled={saving}
              >
                Cancel
              </button>
            </div>

          </form>
        </section>
      )}

      {/* Customer Table */}
      <section className="content-card">
        <h2>Customer List ({customers.length})</h2>

        <input
          type="text"
          placeholder="Search customer..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="search-input"
        />

        {loading ? (
          <p>Loading customers...</p>
        ) : (
          <>
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Phone</th>
                  <th>Address</th>
                  <th>Role</th>
                </tr>
              </thead>

              <tbody>
                {filteredCustomers.map((customer) => (
                  <tr key={customer._id}>
                    <td>{customer._id}</td>
                    <td>{customer.name}</td>
                    <td>{customer.email}</td>
                    <td>{customer.phone}</td>
                    <td>{customer.address}</td>
                    <td>{customer.role}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            {filteredCustomers.length === 0 && (
              <p>No customers found.</p>
            )}
          </>
        )}
      </section>

    </main>
  )
}

export default Customers
