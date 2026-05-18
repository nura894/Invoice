import { useEffect, useState } from "react"
import admin_api from "../../api/admin_axios"






export default function Dashboard() {

  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  
  useEffect(() => {

    async function fetchOrders() {
        
        try{
            const res= await admin_api.get("/admin/all") 
            setOrders(res)
        }catch(err){
            console.log(err)
        }finally{
            setLoading(false)
        }

    }

    fetchOrders()
    
  }, [])
  

  return (
    <div className="min-h-screen bg-slate-100 flex">
      {/* Sidebar */}
      <aside className="w-64 bg-slate-900 text-white p-6 hidden md:flex flex-col">
        <h1 className="text-2xl font-bold mb-10 tracking-wide">
          Admin Panel
        </h1>

        <nav className="space-y-3 text-sm">
          <button className="w-full text-left bg-blue-600 px-4 py-3 rounded-xl font-medium">
            Dashboard
          </button>

          <button className="w-full text-left hover:bg-slate-800 px-4 py-3 rounded-xl transition">
            Staff Accounts
          </button>

          <button className="w-full text-left hover:bg-slate-800 px-4 py-3 rounded-xl transition">
            Categories
          </button>

          <button className="w-full text-left hover:bg-slate-800 px-4 py-3 rounded-xl transition">
            Products
          </button>

          <button className="w-full text-left hover:bg-slate-800 px-4 py-3 rounded-xl transition">
            Orders
          </button>

          <button className="w-full text-left hover:bg-slate-800 px-4 py-3 rounded-xl transition">
            Invoices
          </button>
        </nav>

        <div className="mt-auto pt-10">
          <button className="w-full bg-red-500 hover:bg-red-600 transition px-4 py-3 rounded-xl text-sm font-medium">
            Logout
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-6 md:p-8 overflow-y-auto">
        {/* Topbar */}
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 mb-8">
          <div>
            <h2 className="text-3xl font-bold text-slate-800">
              Dashboard
            </h2>
            <p className="text-slate-500 mt-1 text-sm">
              Welcome back, Admin
            </p>
          </div>

          <div className="bg-white rounded-xl px-4 py-3 shadow-sm border border-slate-200 text-sm text-slate-600">
             Control Center
          </div>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-6 mb-8">
          {orders.map((order) => (
            <div
              key={order.id}
              className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm"
            >
              <p className="text-slate-500 text-sm mb-2">
                {order.}
              </p>

              <div className="flex items-end justify-between">
                <h3 className="text-3xl font-bold text-slate-800">
                  {item.value}
                </h3>

                <span className="text-green-600 text-sm font-medium">
                  {item.change}
                </span>
              </div>
            </div>
          ))}
        </div>

        {/* Recent Orders */}
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="px-6 py-5 border-b border-slate-200 flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold text-slate-800">
                Recent Orders
              </h3>
              <p className="text-sm text-slate-500 mt-1">
                Latest customer purchases
              </p>
            </div>

            <button className="text-sm bg-blue-600 hover:bg-blue-700 transition text-white px-4 py-2 rounded-lg">
              View All
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50 text-slate-600">
                <tr>
                  <th className="text-left px-6 py-4 font-medium">Order ID</th>
                  <th className="text-left px-6 py-4 font-medium">Customer</th>
                  <th className="text-left px-6 py-4 font-medium">Amount</th>
                  <th className="text-left px-6 py-4 font-medium">Status</th>
                </tr>
              </thead>

              <tbody>
                {recentOrders.map((order, index) => (
                  <tr
                    key={index}
                    className="border-t border-slate-100 hover:bg-slate-50 transition"
                  >
                    <td className="px-6 py-4 font-medium text-slate-800">
                      {order.id}
                    </td>

                    <td className="px-6 py-4 text-slate-600">
                      {order.customer}
                    </td>

                    <td className="px-6 py-4 text-slate-600">
                      {order.total}
                    </td>

                    <td className="px-6 py-4">
                      <span
                        className={`px-3 py-1 rounded-full text-xs font-medium ${
                          order.status === "Delivered"
                            ? "bg-green-100 text-green-700"
                            : order.status === "Pending"
                            ? "bg-yellow-100 text-yellow-700"
                            : order.status === "Cancelled"
                            ? "bg-red-100 text-red-700"
                            : "bg-blue-100 text-blue-700"
                        }`}
                      >
                        {order.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  )
}
