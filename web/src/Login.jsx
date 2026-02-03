import React, { useState } from 'react';

function Login({ onLogin }) {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!username || !password) {
            setError('Please enter both username and password');
            return;
        }
        // Basic Auth Token (Base64 encoding)
        const token = btoa(`${username}:${password}`);
        onLogin(token);
    };

    return (
        <div className="min-h-screen bg-[#2b2b2b] flex items-center justify-center font-sans">
            <div className="bg-[#3c3c3c] p-8 rounded-lg border border-[#4a4a4a] shadow-xl w-full max-w-md">
                <div className="flex flex-col items-center mb-8">
                    <img src="/logo.png" alt="Logo" className="w-16 h-16 mb-4" />
                    <h1 className="text-2xl font-bold text-white">ChemViz Pro</h1>
                    <p className="text-[#a0a0a0] text-sm mt-2">Sign in to access your dashboard</p>
                </div>

                <form onSubmit={handleSubmit} className="space-y-6">
                    <div>
                        <label className="block text-sm font-medium text-[#a0a0a0] mb-2">Username</label>
                        <input
                            type="text"
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            className="w-full bg-[#2b2b2b] border border-[#4a4a4a] rounded-md px-4 py-2 text-white focus:outline-none focus:border-[#3b82f6] transition-colors"
                            placeholder="admin"
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-[#a0a0a0] mb-2">Password</label>
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            className="w-full bg-[#2b2b2b] border border-[#4a4a4a] rounded-md px-4 py-2 text-white focus:outline-none focus:border-[#3b82f6] transition-colors"
                            placeholder="••••••••"
                        />
                    </div>

                    {error && <p className="text-red-400 text-sm">{error}</p>}

                    <button
                        type="submit"
                        className="w-full bg-[#3b82f6] text-white py-2 rounded-md font-bold hover:bg-[#2563eb] transition-colors"
                    >
                        Sign In
                    </button>
                </form>
            </div>
        </div>
    );
}

export default Login;
