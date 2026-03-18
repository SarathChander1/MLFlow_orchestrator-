import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from '../blue_print.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
