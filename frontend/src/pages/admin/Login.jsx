import { useState } from "react"
import { useNavigate } from "react-router-dom"
import admin_api, { setAccessToken } from "../../api/admin_axios.js"

function Login() {
    const navigate  = useNavigate()
    const [email,    setEmail]    = useState("")
    const [password, setPassword] = useState("")
    const [error,    setError]    = useState("")
    const [loading,  setLoading]  = useState(false)

    async function handleLogin() {
        if (!email || !password) {
            setError("Email and password are required")
            return
        }

        setError("")
        setLoading(true)

        try {
            
            const formData = new FormData()
            formData.append("username", email) 
            formData.append("password", password)

            const res = await admin_api.post("/admin/login", formData)

            
            setAccessToken(res.data.access_token)

            
            navigate("/admin/orders")

        } catch (err) {
            setError(err.response?.data?.detail || "Login failed")
        } finally {
            setLoading(false)
        }
    }

    
    function handleKeyDown(e) {
        if (e.key === "Enter") handleLogin()
    }

    return (
        <div className="min-h-screen bg-slate-100 flex items-center justify-center">
            <div className="bg-white rounded-2xl shadow-sm border border-slate-200 w-full max-w-md p-10">

                {/* header */}
                <div className="mb-8">
                    <h1 className="text-2xl font-semibold text-slate-800">Admin Login</h1>
                    <p className="text-slate-500 text-sm mt-1">Sign in to your admin panel</p>
                </div>

                {/* error message */}
                {error && (
                    <div className="bg-red-50 border border-red-200 text-red-600 text-sm px-4 py-3 rounded-lg mb-6">
                        {error}
                    </div>
                )}

                {/* email */}
                <div className="mb-4">
                    <label className="block text-sm font-medium text-slate-700 mb-1">
                        Email
                    </label>
                    <input
                        type="email"
                        placeholder="email"
                        value={email}
                        onChange={e => setEmail(e.target.value)}
                        onKeyDown={handleKeyDown}
                        className="w-full px-4 py-2.5 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                </div>

                {/* password */}
                <div className="mb-6">
                    <label className="block text-sm font-medium text-slate-700 mb-1">
                        Password
                    </label>
                    <input
                        type="password"
                        placeholder="password"
                        value={password}
                        onChange={e => setPassword(e.target.value)}
                        onKeyDown={handleKeyDown}
                        className="w-full px-4 py-2.5 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                </div>

                {/* login button */}
                <button
                    onClick={handleLogin}
                    disabled={loading}
                    className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-medium py-2.5 rounded-lg text-sm transition-colors duration-200"
                >
                    {loading ? (
                        <span className="flex items-center justify-center gap-2">
                            <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/>
                                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"/>
                            </svg>
                            Signing in...
                        </span>
                    ) : "Sign in"}
                </button>

            </div>
        </div>
    )
}

export default Login