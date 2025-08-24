import React, { useEffect, useState } from 'react'
import axios from 'axios'

function PipelineStatus({ jobId }) {
  const [status, setStatus] = useState(null)

  useEffect(() => {
    const interval = setInterval(async () => {
      const res = await axios.get(`/api/pipeline/status/${jobId}`)
      setStatus(res.data)
    }, 2000)
    return () => clearInterval(interval)
  }, [jobId])

  if (!status) return <p>Loading status...</p>

  return (
    <div>
      <h2>⚙️ Pipeline Status</h2>
      <p><b>Stage:</b> {status.stage}</p>
      <p><b>Progress:</b> {status.progress}%</p>
      <p><b>Status:</b> {status.status}</p>
    </div>
  )
}

export default PipelineStatus
