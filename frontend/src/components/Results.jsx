import React, { useEffect, useState } from 'react'
import axios from 'axios'

function Results({ jobId }) {
  const [results, setResults] = useState(null)

  useEffect(() => {
    const fetchResults = async () => {
      try {
        const res = await axios.get(`/api/results/${jobId}`)
        setResults(res.data)
      } catch (err) {
        console.error(err)
      }
    }
    fetchResults()
  }, [jobId])

  if (!results) return null

  return (
    <div>
      <h2>📊 Results</h2>
      <p>Total Records: {results.summary.total_records}</p>
      <p>Anomalies Detected: {results.summary.anomalies_detected}</p>
      <p>High Risk: {results.summary.high_risk}</p>
      <p>Medium Risk: {results.summary.medium_risk}</p>
      <p>Low Risk: {results.summary.low_risk}</p>
    </div>
  )
}

export default Results
