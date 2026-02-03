import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js';
import { Bar } from 'react-chartjs-2';
import Login from './Login';

// Register ChartJS defaults for Dark Theme
ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);
ChartJS.defaults.color = '#e0e0e0';
ChartJS.defaults.borderColor = '#4a4a4a';

const API_BASE = 'http://localhost:8000/api';

function App() {
  const [token, setToken] = useState(localStorage.getItem('auth_token'));
  const [activePage, setActivePage] = useState('dashboard');
  const [file, setFile] = useState(null);
  const [datasetId, setDatasetId] = useState(null);
  const [summary, setSummary] = useState(null);
  const [dataRows, setDataRows] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Auth Headers
  const getAuthHeaders = () => {
    return { Authorization: `Basic ${token}` };
  };

  useEffect(() => {
    if (token) {
      fetchHistory();
    }
  }, [token]);

  const handleLogin = (newToken) => {
    localStorage.setItem('auth_token', newToken);
    setToken(newToken);
  };

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    setToken(null);
    setSummary(null);
    setDataRows([]);
    setHistory([]);
  };

  const fetchHistory = async () => {
    try {
      const res = await axios.get(`${API_BASE}/history/`, { headers: getAuthHeaders() });
      setHistory(res.data);
    } catch (err) {
      console.error("Failed to fetch history:", err);
      if (err.response?.status === 401) handleLogout();
    }
  };

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await axios.post(`${API_BASE}/upload/`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
          ...getAuthHeaders()
        },
      });
      setDatasetId(res.data.id);
      await fetchSummary(res.data.id);
      await fetchData(res.data.id);
      await fetchHistory();
      setActivePage('dashboard');
    } catch (err) {
      setError(err.response?.data?.error || 'Upload failed');
      if (err.response?.status === 401) handleLogout();
    } finally {
      setLoading(false);
    }
  };

  const fetchSummary = async (id) => {
    try {
      const res = await axios.get(`${API_BASE}/summary/${id}/`, { headers: getAuthHeaders() });
      setSummary(res.data);
    } catch (err) { console.error(err); }
  };

  const fetchData = async (id) => {
    try {
      const res = await axios.get(`${API_BASE}/data/${id}/`, { headers: getAuthHeaders() });
      setDataRows(res.data);
    } catch (err) { console.error(err); }
  };

  const loadFromHistory = async (id) => {
    setLoading(true);
    setDatasetId(id);
    await fetchSummary(id);
    await fetchData(id);
    setActivePage('dashboard');
    setLoading(false);
  };

  const downloadReport = async () => {
    if (!datasetId) return;
    try {
      const res = await axios.get(`${API_BASE}/report/${datasetId}/`, {
        headers: getAuthHeaders(),
        responseType: 'blob'
      });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `report_${datasetId}.pdf`);
      document.body.appendChild(link);
      link.click();
    } catch (err) {
      console.error("Download failed", err);
    }
  };

  if (!token) {
    return <Login onLogin={handleLogin} />;
  }

  return (
    <div className="flex h-screen bg-[#2b2b2b] text-[#e0e0e0] font-sans selection:bg-blue-500 selection:text-white">

      {/* Sidebar */}
      <aside className="w-64 bg-[#1e1e1e] border-r border-[#3c3c3c] flex flex-col">
        <div className="p-6 flex items-center gap-3">
          <img src="/logo.png" alt="Logo" className="w-8 h-8" />
          <h1 className="text-xl font-bold font-mono tracking-tight text-white">ChemViz Pro</h1>
        </div>

        <nav className="flex-1 px-2 space-y-1">
          <button
            onClick={() => setActivePage('dashboard')}
            className={`w-full text-left px-4 py-3 rounded-md transition-colors flex items-center gap-3
              ${activePage === 'dashboard' ? 'bg-[#3b82f6] text-white' : 'text-[#a0a0a0] hover:bg-[#333] hover:text-white'}`}
          >
            <span className="text-lg">📊</span> Dashboard
          </button>
          <button
            onClick={() => setActivePage('history')}
            className={`w-full text-left px-4 py-3 rounded-md transition-colors flex items-center gap-3
              ${activePage === 'history' ? 'bg-[#3b82f6] text-white' : 'text-[#a0a0a0] hover:bg-[#333] hover:text-white'}`}
          >
            <span className="text-lg">🕒</span> History
          </button>
        </nav>

        <div className="p-4 border-t border-[#3c3c3c]">
          <button onClick={handleLogout} className="w-full text-red-400 hover:text-red-300 text-sm font-medium flex items-center gap-2 px-2">
            🚪 Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto p-8">

        {/* Dashboard View */}
        {activePage === 'dashboard' && (
          <div key="dashboard" className="max-w-7xl mx-auto space-y-6 animate-fade-in">

            {/* Header / Upload */}
            <div className="flex justify-between items-center bg-[#3c3c3c] p-4 rounded-lg border border-[#4a4a4a]">
              <div className="flex items-center gap-4">
                <h2 className="text-2xl font-bold text-white">Dashboard</h2>
                {summary && (
                  <button onClick={downloadReport} className="text-sm bg-[#1e1e1e] hover:bg-[#333] text-[#a0a0a0] px-3 py-1 rounded border border-[#4a4a4a] flex items-center gap-2 transition-colors">
                    📄 Download PDF
                  </button>
                )}
              </div>
              <div className="flex items-center gap-4">
                <input
                  type="file"
                  accept=".csv"
                  onChange={handleFileChange}
                  className="text-sm text-[#a0a0a0] file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:bg-[#4b5563] file:text-white hover:file:bg-[#374151] cursor-pointer"
                />
                <button
                  onClick={handleUpload}
                  disabled={loading || !file}
                  className="bg-[#3b82f6] text-white px-6 py-2 rounded-md hover:bg-[#2563eb] disabled:opacity-50 disabled:cursor-not-allowed font-medium transition-colors"
                >
                  {loading ? 'Uploading...' : 'Upload CSV'}
                </button>
              </div>
            </div>
            {error && <div className="bg-red-900/50 border border-red-500 text-red-200 p-4 rounded-md">{error}</div>}

            {summary ? (
              <>
                {/* Metric Cards */}
                <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 md:gap-6">
                  <MetricCard title="Total Equipment" value={summary.total_count} icon="/Chemical_Equipment_Icon.png" />
                  <MetricCard title="Avg Flowrate" value={summary.average_metrics.flowrate?.toFixed(2)} icon="/Flowrate_Icon.png" />
                  <MetricCard title="Avg Pressure" value={summary.average_metrics.pressure?.toFixed(2)} icon="/Pressure_Icon.png" />
                  <MetricCard title="Avg Temperature" value={summary.average_metrics.temperature?.toFixed(2)} icon="/Temperature_Icon.png" />
                </div>

                {/* Content Grid (Chart + Table) */}
                <div className="grid grid-cols-1 lg:grid-cols-5 gap-6 h-[500px]">

                  {/* Chart Section */}
                  <div className="lg:col-span-3 bg-[#3c3c3c] p-6 rounded-lg border border-[#4a4a4a] flex flex-col">
                    <h3 className="text-lg font-semibold text-white mb-4">Equipment Type Distribution</h3>
                    <div className="flex-1 min-h-0">
                      <Bar
                        data={{
                          labels: summary.type_distribution.map(d => d.equipment_type),
                          datasets: [{
                            label: 'Count',
                            data: summary.type_distribution.map(d => d.count),
                            backgroundColor: '#3b82f6',
                            borderRadius: 4,
                            barThickness: 40,
                          }]
                        }}
                        options={{
                          responsive: true,
                          maintainAspectRatio: false,
                          plugins: {
                            legend: { display: false },
                            grid: { color: '#4a4a4a' }
                          },
                          scales: {
                            y: { grid: { color: '#4a4a4a' }, ticks: { color: '#a0a0a0' } },
                            x: { grid: { display: false }, ticks: { color: '#a0a0a0' } }
                          }
                        }}
                      />
                    </div>
                  </div>

                  {/* Table Section */}
                  <div className="lg:col-span-2 bg-[#3c3c3c] rounded-lg border border-[#4a4a4a] flex flex-col overflow-hidden">
                    <div className="p-4 border-b border-[#4a4a4a] bg-[#333333]">
                      <h3 className="text-lg font-semibold text-white">Raw Data List</h3>
                    </div>
                    <div className="flex-1 overflow-auto">
                      <table className="w-full text-left text-sm">
                        <thead className="bg-[#2b2b2b] text-[#a0a0a0] sticky top-0">
                          <tr>
                            <th className="p-3 font-medium">Name</th>
                            <th className="p-3 font-medium">Type</th>
                            <th className="p-3 font-medium">Flow</th>
                            <th className="p-3 font-medium">Press</th>
                            <th className="p-3 font-medium">Temp</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-[#4a4a4a]">
                          {dataRows.map(row => (
                            <tr key={row.id} className="hover:bg-[#444444] transition-colors">
                              <td className="p-3 text-white font-medium">{row.equipment_name}</td>
                              <td className="p-3 text-[#cccccc]">{row.equipment_type}</td>
                              <td className="p-3 text-[#a0a0a0]">{row.flowrate}</td>
                              <td className="p-3 text-[#a0a0a0]">{row.pressure}</td>
                              <td className="p-3 text-[#a0a0a0]">{row.temperature}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
              </>
            ) : (
              <div className="flex flex-col items-center justify-center h-96 bg-[#3c3c3c] rounded-lg border border-[#4a4a4a] border-dashed">
                <div className="text-6xl mb-4 opacity-20">📂</div>
                <p className="text-xl text-[#a0a0a0]">No data loaded.</p>
                <p className="text-sm text-[#666]">Upload a CSV file or select from History to begin.</p>
              </div>
            )}
          </div>
        )}

        {/* History View */}
        {activePage === 'history' && (
          <div key="history" className="max-w-4xl mx-auto animate-fade-in">
            <h2 className="text-3xl font-bold text-white mb-8">Upload History</h2>
            <div className="bg-[#3c3c3c] rounded-lg border border-[#4a4a4a] overflow-hidden">
              <ul>
                {history.map((item, index) => (
                  <li key={item.id} className={`flex justify-between items-center p-6 border-b border-[#4a4a4a] hover:bg-[#444] transition-colors ${index === history.length - 1 ? 'border-none' : ''}`}>
                    <div>
                      <p className="text-lg font-bold text-white mb-1">{item.filename}</p>
                      <p className="text-[#a0a0a0] text-sm flex items-center gap-2">
                        📅 {new Date(item.uploaded_at).toLocaleString()}
                        <span className="bg-[#4b5563] text-xs px-2 py-0.5 rounded-full text-white">ID: {item.id}</span>
                      </p>
                    </div>
                    <button
                      onClick={() => loadFromHistory(item.id)}
                      className="bg-[#3b82f6]/10 text-[#3b82f6] px-4 py-2 rounded-md hover:bg-[#3b82f6] hover:text-white transition-all font-medium border border-[#3b82f6]/20"
                    >
                      Load Data
                    </button>
                  </li>
                ))}
              </ul>
              {history.length === 0 && (
                <div className="p-12 text-center text-[#a0a0a0]">No history available.</div>
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

function MetricCard({ title, value, icon }) {
  return (
    <div className="bg-[#3c3c3c] p-4 rounded-lg border border-[#4a4a4a] shadow-sm flex items-center justify-between overflow-hidden">
      <div className="flex-1 min-w-0 mr-3">
        <p className="text-[#a0a0a0] text-xs font-medium uppercase tracking-wider truncate mb-1" title={title}>{title}</p>
        <p className="text-2xl font-bold text-white truncate">{value || '0'}</p>
      </div>

      {/* Icon Slot */}
      <div className="w-10 h-10 flex-shrink-0 bg-[#4b5563]/30 rounded-full flex items-center justify-center p-2">
        {icon ? (
          <img src={icon} alt={title} className="w-full h-full object-contain opacity-90" onError={(e) => { e.target.style.display = 'none'; e.target.parentElement.style.backgroundColor = '#a0a0a0'; }} />
        ) : (
          <div className="w-4 h-4 bg-[#a0a0a0] rounded-full"></div>
        )}
      </div>
    </div>
  );
}

export default App;
