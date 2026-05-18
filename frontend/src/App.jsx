import { Route, Routes } from "react-router-dom"
import Login from "./pages/admin/Login"
// import Dashboard from "./pages/admin/Dashboard"

import { BrowserRouter } from 'react-router-dom'
import Order from "./pages/admin/orders/Orders"

function App() {
  

  return (
    
    <BrowserRouter>
      <Routes>

        <Route path="/admin/login" element={<Login/>}/>

        {/* <Route path="/admin/dashboard" element={<Dashboard />} />  */}
        
        <Route path="/admin/orders" element={<Order/>}/>
        
        
      </Routes>
    </BrowserRouter>
    
  )
}

export default App
