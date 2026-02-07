'use client';

import { useEffect, useState } from 'react';
import { useAuth } from '@/lib/auth-context';
import { useRouter } from 'next/navigation';
import Navigation from '@/components/Navigation';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000';

export default function GoogleConsolePage() {
  const { user, loading } = useAuth();
  const router = useRouter();
  const [authorized, setAuthorized] = useState(false);
  const [sites, setSites] = useState<any[]>([]);
  const [selectedSite, setSelectedSite] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [data, setData] = useState<any>(null);
  const [loadingData, setLoadingData] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!loading && !user) {
      router.push('/signin');
    }
  }, [user, loading, router]);

  const handleAuthorize = async () => {
    try {
      const response = await fetch(`${API_URL}/api/gsc/auth-url`, {
        credentials: 'include',
      });
      const data = await response.json();
      
      if (data.auth_url) {
        window.open(data.auth_url, '_blank');
      }
    } catch (err: any) {
      setError(err.message);
    }
  };

  const fetchSites = async () => {
    try {
      const response = await fetch(`${API_URL}/api/gsc/sites`, {
        credentials: 'include',
      });
      const data = await response.json();
      
      if (response.ok) {
        setSites(data.sites);
        setAuthorized(true);
      }
    } catch (err: any) {
      setError(err.message);
    }
  };

  const fetchData = async () => {
    if (!selectedSite || !startDate || !endDate) {
      setError('Please select a site and date range');
      return;
    }

    setLoadingData(true);
    setError('');

    try {
      const response = await fetch(`${API_URL}/api/gsc/data`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify({
          site_url: selectedSite,
          start_date: startDate,
          end_date: endDate,
        }),
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.error || 'Failed to fetch data');
      }

      setData(result);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoadingData(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-xl">Loading...</div>
      </div>
    );
  }

  if (!user) {
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-7xl mx-auto">
          <div className="bg-white rounded-lg shadow-md p-6 mb-6">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              Google Search Console
            </h1>
            <p className="text-gray-600">
              View all your Search Console data without the 1,000-page limit
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            {!authorized ? (
              <div className="text-center py-12">
                <p className="text-gray-600 mb-6">
                  Connect your Google Search Console account to get started
                </p>
                <button
                  onClick={handleAuthorize}
                  className="px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg transition"
                >
                  Authorize with Google
                </button>
                <button
                  onClick={fetchSites}
                  className="ml-4 px-6 py-3 bg-green-600 hover:bg-green-700 text-white font-semibold rounded-lg transition"
                >
                  Check Authorization
                </button>
              </div>
            ) : (
              <div className="space-y-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Select Property
                  </label>
                  <select
                    value={selectedSite}
                    onChange={(e) => setSelectedSite(e.target.value)}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
                  >
                    <option value="">Choose a property...</option>
                    {sites.map((site, idx) => (
                      <option key={idx} value={site.siteUrl}>
                        {site.siteUrl}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Date range and fetch button would go here */}
                <p className="text-sm text-gray-500">
                  Full implementation with date range picker and data visualization coming soon...
                </p>
              </div>
            )}

            {error && (
              <div className="mt-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
                {error}
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

