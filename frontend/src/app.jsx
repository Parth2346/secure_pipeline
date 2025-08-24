import React, { useState } from 'react'
import FileUpload from './components/FileUpload'
import PipelineStatus from './components/PipelineStatus'
import Results from './components/Results'

function App() {
  const [jobId, setJobId] = useState(null)

  return (
    <div style={{ padding: '2rem' }}>
      <h1>🔐 Secure ML Pipeline</h1>
      <FileUpload setJobId={setJobId} />
      {jobId && <PipelineStatus jobId={jobId} />}
      {jobId && <Results jobId={jobId} />}
    </div>
  )
}

export default App
