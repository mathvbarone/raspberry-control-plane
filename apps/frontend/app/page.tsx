'use client';

import { useEffect, useState } from 'react';

interface SensorData {
  sensor_id: string;
  value: number;
  unit?: string;
  timestamp?: string;
}

interface RaspberryPiData {
  device_id: string;
  sensor_data: SensorData[];
  system_info?: Record<string, any>;
  timestamp?: string;
}

interface ApiResponse {
  count: number;
  data: RaspberryPiData[];
}

export default function Home() {
  const [data, setData] = useState<ApiResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [health, setHealth] = useState<any>(null);

  const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

  const fetchData = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${apiUrl}/api/data?limit=10`);
      if (!response.ok) throw new Error('Failed to fetch data');
      const result = await response.json();
      setData(result);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };

  const fetchHealth = async () => {
    try {
      const response = await fetch(`${apiUrl}/health`);
      console.log("apiUrl", apiUrl)
      const result = await response.json();
      setHealth(result);
    } catch (err) {
      console.error('Health check failed:', err);
    }
  };

  useEffect(() => {
    fetchHealth();
    fetchData();
    const interval = setInterval(fetchData, 5000); // Refresh every 5 seconds
    return () => clearInterval(interval);
  }, []);

  return(
    <div className="flex min-h-screen items-center justify-center bg-zinc-50 font-sans dark:bg-black">
      <main className="flex min-h-screen w-full max-w-6xl flex-col items-center justify-between py-16 px-8 bg-white dark:bg-black sm:items-start">
        <div className="w-full">
          <div className="mb-8">
            <h1 className="text-4xl font-semibold leading-tight text-black dark:text-zinc-50 mb-2">
              Raspberry Pi Control Plane
            </h1>
            {health && (
              <div className="flex items-center gap-2 mt-4">
                <div className={`w-3 h-3 rounded-full ${health.status === 'healthy' ? 'bg-green-500' : 'bg-red-500'}`}></div>
                <span className="text-sm text-gray-600 dark:text-gray-400">
                  API Status: {health.status} | Data Count: {health.data_count}
                </span>
              </div>
            )}
          </div>

          {error && (
            <div className="mb-4 p-4 bg-red-100 dark:bg-red-900/30 border border-red-400 text-red-700 dark:text-red-400 rounded">
              Error: {error}
            </div>
          )}

          {loading && !data && (
            <div className="text-center py-8">
              <p className="text-gray-600 dark:text-gray-400">Loading data...</p>
            </div>
          )}

          {data && (
            <div className="space-y-4">
              <div className="mb-4">
                <h2 className="text-2xl font-semibold text-black dark:text-zinc-50 mb-2">
                  Recent Data ({data.count} total entries)
                </h2>
                <button
                  onClick={fetchData}
                  className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition"
                >
                  Refresh
                </button>
              </div>

              {data.data.length === 0 ? (
                <div className="p-8 bg-gray-100 dark:bg-gray-800 rounded text-center">
                  <p className="text-gray-600 dark:text-gray-400">
                    No data received yet. Send data from your Raspberry Pi to see it here.
                  </p>
                </div>
              ) : (
                <div className="space-y-4">
                  {data.data.map((entry, idx) => (
                    <div
                      key={idx}
                      className="p-6 bg-gray-50 dark:bg-gray-900 rounded-lg border border-gray-200 dark:border-gray-700"
                    >
                      <div className="mb-4">
                        <h3 className="text-lg font-semibold text-black dark:text-zinc-50">
                          Device: {entry.device_id}
                        </h3>
                        {entry.timestamp && (
                          <p className="text-sm text-gray-500 dark:text-gray-400">
                            {new Date(entry.timestamp).toLocaleString()}
                          </p>
                        )}
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                        {entry.sensor_data.map((sensor, sensorIdx) => (
                          <div
                            key={sensorIdx}
                            className="p-4 bg-white dark:bg-gray-800 rounded border border-gray-200 dark:border-gray-700"
                          >
                            <div className="text-sm font-medium text-gray-600 dark:text-gray-400">
                              {sensor.sensor_id}
                            </div>
                            <div className="text-2xl font-bold text-black dark:text-zinc-50 mt-1">
                              {sensor.value} {sensor.unit || ''}
                            </div>
                            {sensor.timestamp && (
                              <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                                {new Date(sensor.timestamp).toLocaleTimeString()}
                              </div>
                            )}
                          </div>
                        ))}
                      </div>

                      {entry.system_info && (
                        <div className="mt-4 p-4 bg-gray-100 dark:bg-gray-800 rounded">
                          <h4 className="text-sm font-semibold text-black dark:text-zinc-50 mb-2">
                            System Info
                          </h4>
                          <pre className="text-xs text-gray-600 dark:text-gray-400 overflow-x-auto">
                            {JSON.stringify(entry.system_info, null, 2)}
                          </pre>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
