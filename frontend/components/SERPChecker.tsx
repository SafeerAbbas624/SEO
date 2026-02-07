'use client';

import { useState } from 'react';
import SearchForm from './serp/SearchForm';
import SearchResults from './serp/SearchResults';
import SearchHistory from './serp/SearchHistory';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000';

export default function SERPChecker() {
  const [activeTab, setActiveTab] = useState<'search' | 'history'>('search');
  const [keyword, setKeyword] = useState('');
  const [location, setLocation] = useState('');
  const [googleUrls, setGoogleUrls] = useState<any[]>([]);
  const [mapsUrls, setMapsUrls] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleGenerateUrls = async (kw: string, loc: string) => {
    setKeyword(kw);
    setLocation(loc);
    setLoading(true);
    setError('');

    try {
      const response = await fetch(`${API_URL}/api/serp/generate-urls`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify({ keyword: kw, location: loc }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Failed to generate URLs');
      }

      setGoogleUrls(data.google_urls);
      setMapsUrls(data.maps_urls);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto">
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Local SERP Checker
        </h1>
        <p className="text-gray-600">
          Check your local search rankings on Google and Google Maps
        </p>
      </div>

      <div className="bg-white rounded-lg shadow-md">
        <div className="border-b border-gray-200">
          <nav className="flex -mb-px">
            <button
              onClick={() => setActiveTab('search')}
              className={`px-6 py-4 text-sm font-medium border-b-2 transition ${
                activeTab === 'search'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Search
            </button>
            <button
              onClick={() => setActiveTab('history')}
              className={`px-6 py-4 text-sm font-medium border-b-2 transition ${
                activeTab === 'history'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              History
            </button>
          </nav>
        </div>

        <div className="p-6">
          {activeTab === 'search' ? (
            <>
              <SearchForm onSubmit={handleGenerateUrls} loading={loading} />
              {error && (
                <div className="mt-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
                  {error}
                </div>
              )}
              {(googleUrls.length > 0 || mapsUrls.length > 0) && (
                <SearchResults
                  keyword={keyword}
                  location={location}
                  googleUrls={googleUrls}
                  mapsUrls={mapsUrls}
                />
              )}
            </>
          ) : (
            <SearchHistory />
          )}
        </div>
      </div>
    </div>
  );
}

