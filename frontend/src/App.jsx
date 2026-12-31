import { useState } from 'react'
import './App.css'

const TOWNS = [
  'ANG MO KIO', 'BEDOK', 'BISHAN', 'BUKIT BATOK', 'BUKIT MERAH',
  'BUKIT PANJANG', 'BUKIT TIMAH', 'CENTRAL AREA', 'CHOA CHU KANG',
  'CLEMENTI', 'GEYLANG', 'HOUGANG', 'JURONG EAST', 'JURONG WEST',
  'KALLANG/WHAMPOA', 'MARINE PARADE', 'PASIR RIS', 'PUNGGOL',
  'QUEENSTOWN', 'SEMBAWANG', 'SENGKANG', 'SERANGOON', 'TAMPINES',
  'TOA PAYOH', 'WOODLANDS', 'YISHUN',
]

const FLAT_TYPES = [
  '1 ROOM', '2 ROOM', '3 ROOM', '4 ROOM', '5 ROOM',
  'EXECUTIVE', 'MULTI-GENERATION',
]

function App() {
  // get user input for each of the details
  const [postal_code, setPostal_code] = useState('')
  const [town, setTown] = useState('')
  const [flat_type, setFlat_type] = useState('')
  const [floor, setFloor] = useState('')
  const [lease_left, setLease_left] = useState('')
  const [floor_area_sqm, setFloor_area_sqm] = useState('')
  //month can be determined without user input
  const month = new Date().toISOString().slice(0, 7)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [flats, setFlats] = useState([])

  async function handleFind() {
    const response = await fetch(`http://localhost:8000/lookup?postal=${postal_code}`)
    const data = await response.json()
    setResult(null)
    if (!response.ok) {
      setError(data.detail)
      return
    }
    setError(null)
    setTown(data.town)
    setLease_left(data.lease_left)
    setFlats(data.flats)
    if (data.flats.length === 1) {
      setFlat_type(data.flats[0].flat_type)
      setFloor_area_sqm(data.flats[0].usual_area)
    } else {
      setFlat_type('')
      setFloor_area_sqm('')
    }
  }

  function handleFlatType(e) {
    const chosen = e.target.value
    setFlat_type(chosen)
    const match = flats.find((flat) => flat.flat_type === chosen)
    if (match) {
      setFloor_area_sqm(match.usual_area)
    }
  }

  async function handleEstimate() {
    const response = await fetch('http://localhost:8000/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        town: town.toUpperCase(),
        flat_type: flat_type,
        floor_area_sqm: floor_area_sqm,
        storey_range: `${floor} TO ${floor}`,
        remaining_lease: `${lease_left} years`,
        month: month,
      }),
    })
    const data = await response.json()
    if (!response.ok) {
      setResult(null)
      setError(typeof data.detail === 'string' ? data.detail : 'Please fill in every box.')
      return
    }
    setError(null)
    setResult(data)
  }

    let choices = FLAT_TYPES
  if (flats.length > 0) {
    choices = FLAT_TYPES.filter((type) => flats.some((flat) => flat.flat_type === type))
  }

  return (
    <div className="page">
      <div className="welcome">
        <div className="mascot">🐶</div>
        <h1>Kopi & Keys</h1>
        <p>Which flat are we pricing today?</p>
      </div>
    
      <label className="postal">
        Postal code (optional)
        <input
          value={postal_code}
          onChange={(e) => {
            setPostal_code(e.target.value)
            setFlats([])
          }}
          maxLength={6}
          placeholder="Know the block? We'll fill in the rest"
        />
      </label>
            <button type="button" className="estimate" onClick={handleFind}>Find</button>

      <label>
        Town
        <input
          list="towns"
          value={town}
          onChange={(e) => setTown(e.target.value)}
          placeholder="eg. Bedok"
        />
      </label>
      <datalist id="towns">
        {TOWNS.map((name) => (
          <option key={name} value={name} />
        ))}
      </datalist>

      <label>
        Flat type
        <select value={flat_type} onChange={handleFlatType}>
          <option value="">Choose one</option>
          {choices.map((type) => (
            <option key={type} value={type}>{type}</option>
          ))}
        </select>
      </label>

      <label>
        Floor
        <input
          type="number"
          value={floor}
          onChange={(e) => setFloor(e.target.value)}
          placeholder="e.g. 8"
        />
      </label>

      <label>
        Lease left (years)
        <input
          type="number"
          value={lease_left}
          onChange={(e) => setLease_left(e.target.value)}
          placeholder="e.g. 60"
        />
      </label>

      <label>
        Floor area (sqm)
        <input
          type="number"
          value={floor_area_sqm}
          onChange={(e) => setFloor_area_sqm(e.target.value)}
          placeholder="e.g. 92"
        />
      </label>

      {/* 5. This button does nothing yet. Next step: call /predict */}
      <button type="button" className="estimate" onClick={handleEstimate}>Estimate price</button>
      {result && (
        <div className="price-card">
          <h2>${result.price}</h2>
          <p>Likely between ${result.low} and ${result.high}</p>
        </div>
      )}

      {error && <p className="error">{error}</p>}
      {result && result.warning && <p className="warning">{result.warning}</p>}

      <div className="summary">
        <h2>Your selections</h2>
        <p>Postal code: {postal_code}</p>
        <p>Town: {town}</p>
        <p>Flat type: {flat_type}</p>
        <p>Floor: {floor}</p>
        <p>Lease left: {lease_left} years</p>
        <p>Floor area: {floor_area_sqm} sqm</p>
        <p>Month: {month}</p>
      </div>
    </div>
  )
}

export default App
