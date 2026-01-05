import React, { useState, useEffect } from 'react';

const Dashboard = () => {
    const [logs, setLogs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    // Function to fetch logs from the API
    const fetchLogs = async () => {
        try {
            const response = await fetch('http://localhost:5000/api/telemetry');
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            const data = await response.json();
            setLogs(data);
            setLoading(false);
        } catch (err) {
            console.error("Failed to fetch logs:", err);
            setError(err.message);
            setLoading(false);
        }
    };

    // Poll for new data every 2 seconds
    useEffect(() => {
        fetchLogs(); // Initial fetch
        const interval = setInterval(fetchLogs, 2000);
        return () => clearInterval(interval);
    }, []);

    if (loading && logs.length === 0) return <div className="p-4">Loading telemetry...</div>;
    if (error) return <div className="p-4 text-red-500">Error: {error}</div>;

    return (
        <div className="p-6 bg-gray-100 min-h-screen">
            <h1 className="text-3xl font-bold mb-6 text-gray-800">ArchSentinel Dashboard</h1>

            <div className="overflow-x-auto shadow-md sm:rounded-lg">
                <table className="w-full text-sm text-left text-gray-500">
                    <thead className="text-xs text-gray-700 uppercase bg-gray-50">
                        <tr>
                            <th scope="col" className="px-6 py-3">Timestamp</th>
                            <th scope="col" className="px-6 py-3">PID</th>
                            <th scope="col" className="px-6 py-3">UID</th>
                            <th scope="col" className="px-6 py-3">Command</th>
                            <th scope="col" className="px-6 py-3">Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        {logs.map((log) => (
                            <tr
                                key={log.id || Math.random()} // Fallback key if id is missing in PoC
                                className={`border-b ${log.isSuspicious ? 'bg-red-100 text-red-900 border-red-200' : 'bg-white hover:bg-gray-50'}`}
                            >
                                <td className="px-6 py-4">
                                    {new Date(log.timestamp).toLocaleString()}
                                </td>
                                <td className="px-6 py-4">{log.pid}</td>
                                <td className="px-6 py-4">{log.uid}</td>
                                <td className="px-6 py-4 font-medium">{log.command}</td>
                                <td className="px-6 py-4">
                                    {log.isSuspicious ? (
                                        <span className="bg-red-500 text-white text-xs font-bold px-2 py-1 rounded">SUSPICIOUS</span>
                                    ) : (
                                        <span className="bg-green-500 text-white text-xs font-bold px-2 py-1 rounded">NORMAL</span>
                                    )}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>

                {logs.length === 0 && (
                    <div className="p-4 text-center text-gray-500">No telemetry data received yet.</div>
                )}
            </div>
        </div>
    );
};

export default Dashboard;
