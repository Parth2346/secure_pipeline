import React, { useState } from 'react'
import axios from 'axios'

function FileUpload({ setJobId }) {
  const [file, setFile] = useState(null)

  const handleUpload = async () => {
    if (!file) return alert("Pick a file first")

    const formData = new FormData()
    formData.append("file", file)

    const res = await axios.post("/api/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" }
    })

    const fileId = res.data.file_id

    // Start pipeline
    const pipelineRes = await axios.post("/api/pipeline/start", {
      config: { model_type: "ensemble", sensitivity: 0.75, real_time: false },
      file_ids: [fileId]
    })

    setJobId(pipelineRes.data.job_id)
  }

  return (
    <div>
      <h2>📤 Upload File</h2>
      <input type="file" onChange={(e) => setFile(e.target.files[0])} />
      <button onClick={handleUpload}>Upload & Start</button>
    </div>
  )
}

export default FileUpload
