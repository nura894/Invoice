import { useState, useEffect } from "react"
import admin_api from "../../../api/admin_axios.js"


export default function Order() {
    const [orders, setOrders] = useState([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState("")


    useEffect(() => {
        fetchOrders()
    }, [])

    async function fetchOrders() {
        
        try {
            const res = await admin_api.get("/admin/orders/all")
            setOrders(res.data)
        } catch (err) {
            console.log(err)
            setError("Failed to fetch orders")
        } finally {
            setLoading(false)
        }

    }

    async function updateStatus(orderId, status) {
        try {
            const result = await admin_api.patch(`/admin/orders/${orderId}`, { status, })

            setOrders((prev) =>
                prev.map((order) =>
                    order.id === orderId ? result.data : order)
            )
        } catch (err) {
            console.log(err)
            alert("failed to update status")
        }

    }

    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-slate-100">
                <h1 className="text-2xl font-semibold text-slate-700">
                    Loading Orders...
                </h1>
            </div>
        )
    }


    return (
        <div className="min-h-screen bg-slate-100 p-6">
            <div className="max-w-7xl mx-auto">

                {/* Header */}
                <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 mb-8">
                    <div>
                        <h1 className="text-3xl font-bold text-slate-800">
                            Orders Management
                        </h1>

                        <p className="text-slate-500 mt-1 text-sm">
                            View and manage customer orders
                        </p>
                    </div>

                    <button
                        onClick={fetchOrders}
                        className="bg-blue-600 hover:bg-blue-700 text-white px-5 py-2.5 rounded-xl text-sm font-medium transition"
                    >
                        Refresh Orders
                    </button>
                </div>

                {/* Error */}
                {error && (
                    <div className="bg-red-50 border border-red-200 text-red-600 px-4 py-3 rounded-xl mb-6 text-sm">
                        {error}
                    </div>
                )}

                {/* Table */}
                <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
                    <div className="overflow-x-auto">
                        <table className="w-full text-sm">
                            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600">
                                <tr>
                                    <th className="px-6 py-4 text-left font-semibold">
                                        Order ID
                                    </th>

                                    <th className="px-6 py-4 text-left font-semibold">
                                        Customer
                                    </th>

                                    <th className="px-6 py-4 text-left font-semibold">
                                        Email
                                    </th>

                                    <th className="px-6 py-4 text-left font-semibold">
                                        Total
                                    </th>

                                    <th className="px-6 py-4 text-left font-semibold">
                                        Status
                                    </th>

                                    <th className="px-6 py-4 text-left font-semibold">
                                        Update Status
                                    </th>
                                </tr>
                            </thead>

                            <tbody>
                                {orders.length > 0 ? (
                                    orders.map((order) => (
                                        <tr
                                            key={order.id}
                                            className="border-b border-slate-100 hover:bg-slate-50 transition"
                                        >
                                            <td className="px-6 py-4 font-medium text-slate-800">
                                                #{order.id}
                                            </td>

                                            <td className="px-6 py-4 text-slate-600">
                                                {order.customer?.name || "Unknown"}
                                            </td>

                                            <td className="px-6 py-4 text-slate-600">
                                                {order.customer?.email || "N/A"}
                                            </td>

                                            <td className="px-6 py-4 text-slate-600 font-medium">
                                                ${order.total_price}
                                            </td>

                                            <td className="px-6 py-4">
                                                <span
                                                    className={`px-3 py-1 rounded-full text-xs font-medium ${order.status === "pending"
                                                            ? "bg-yellow-100 text-yellow-700"
                                                            : order.status === "confirmed"
                                                                ? "bg-blue-100 text-blue-700"
                                                                : order.status === "shipped"
                                                                    ? "bg-purple-100 text-purple-700"
                                                                    : order.status === "delivered"
                                                                        ? "bg-green-100 text-green-700"
                                                                        : "bg-red-100 text-red-700"
                                                        }`}
                                                >
                                                    {order.status}
                                                </span>
                                            </td>

                                            <td className="px-6 py-4">
                                                <select
                                                    value={order.status}
                                                    onChange={(e) =>
                                                        updateStatus(order.id, e.target.value)
                                                    }
                                                    className="border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                                                >
                                                    <option value="pending">Pending</option>
                                                    <option value="confirmed">Confirmed</option>
                                                    <option value="shipped">Shipped</option>
                                                    <option value="delivered">Delivered</option>
                                                    <option value="cancelled">Cancelled</option>
                                                </select>
                                            </td>
                                        </tr>
                                    ))
                                ) : (
                                    <tr>
                                        <td
                                            colSpan="6"
                                            className="text-center py-10 text-slate-500"
                                        >
                                            No orders found
                                        </td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    )
}




