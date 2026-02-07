'use client';

import { useState } from 'react';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000';

interface SearchResultsProps {
  keyword: string;
  location: string;
  googleUrls: any[];
  mapsUrls: any[];
}

export default function SearchResults({ keyword, location, googleUrls, mapsUrls }: SearchResultsProps) {
  const [scrapingGoogle, setScrapingGoogle] = useState(false);
  const [scrapingMaps, setScrapingMaps] = useState(false);
  const [googleResults, setGoogleResults] = useState<any>(null);
  const [mapsResults, setMapsResults] = useState<any>(null);
  const [customUrl, setCustomUrl] = useState('');
  const [customResult, setCustomResult] = useState<any>(null);
  const [error, setError] = useState('');

  const handleScrapeGoogle = async (url: string) => {
    setScrapingGoogle(true);
    setError('');
    setGoogleResults(null);

    try {
      // Open URL in new tab
      window.open(url, '_blank');

      // Start scraping
      const response = await fetch(`${API_URL}/api/serp/scrape-google`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify({ url, keyword, location }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Failed to scrape results');
      }

      setGoogleResults(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setScrapingGoogle(false);
    }
  };

  const handleScrapeMaps = async (url: string) => {
    setScrapingMaps(true);
    setError('');
    setMapsResults(null);

    try {
      // Open URL in new tab
      window.open(url, '_blank');

      // Start scraping
      const response = await fetch(`${API_URL}/api/serp/scrape-maps`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify({ url, keyword, location }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Failed to scrape results');
      }

      setMapsResults(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setScrapingMaps(false);
    }
  };

  const handleScrapeCustom = async () => {
    if (!customUrl.trim()) {
      setError('Please enter a URL');
      return;
    }

    setError('');
    setCustomResult(null);

    try {
      const response = await fetch(`${API_URL}/api/serp/scrape-custom`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify({ url: customUrl, keyword }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Failed to scrape custom URL');
      }

      setCustomResult(data.result);
    } catch (err: any) {
      setError(err.message);
    }
  };

  return (
    <div className="mt-8 space-y-8">
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          {error}
        </div>
      )}

      {/* Google Search Results */}
      {googleUrls.length > 0 && (
        <div className="border border-gray-200 rounded-lg p-6">
          <div className="mb-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">
              Google Search Results
            </h2>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              <div>
                <span className="text-gray-600">Search Term:</span>
                <p className="font-semibold text-gray-900">{keyword}</p>
              </div>
              <div>
                <span className="text-gray-600">Location:</span>
                <p className="font-semibold text-gray-900">{location}</p>
              </div>
              <div>
                <span className="text-gray-600">Language:</span>
                <p className="font-semibold text-gray-900">EN</p>
              </div>
              <div>
                <span className="text-gray-600">Search Engine:</span>
                <p className="font-semibold text-gray-900">GOOGLE</p>
              </div>
            </div>
          </div>

          <div className="border-t border-gray-200 pt-6">
            <p className="text-gray-700 mb-4 font-medium">
              Click a link below to open it and start scraping:
            </p>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
              {googleUrls.map((urlData, index) => (
                <button
                  key={index}
                  onClick={() => handleScrapeGoogle(urlData.url)}
                  disabled={scrapingGoogle}
                  className="flex flex-col items-center justify-center p-4 border-2 border-gray-300 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <svg className="w-8 h-8 mb-2" viewBox="0 0 24 24">
                    <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                    <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                    <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
                    <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
                  </svg>
                  <span className="font-semibold text-gray-900">Page {urlData.page}</span>
                </button>
              ))}
            </div>
          </div>

          {scrapingGoogle && (
            <div className="mt-6 text-center">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              <p className="mt-2 text-gray-600">Scraping results... This may take a few minutes.</p>
            </div>
          )}

          {googleResults && googleResults.results && (
            <div className="mt-6 border-t border-gray-200 pt-6">
              <h3 className="text-xl font-bold text-gray-900 mb-4">Scraped Results ({googleResults.results.length} websites)</h3>
              <div className="space-y-4">
                {googleResults.results.map((result: any, index: number) => (
                  <div key={index} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex justify-between items-start mb-2">
                      <h4 className="font-semibold text-gray-900">{result.title || 'No title'}</h4>
                      <span className="text-sm text-gray-500">Position: {index + 1}</span>
                    </div>
                    <p className="text-sm text-blue-600 mb-2 truncate">{result.url}</p>
                    <p className="text-sm text-gray-600 mb-3">{result.meta_description || 'No description'}</p>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-xs">
                      <div className="bg-gray-50 p-2 rounded">
                        <span className="text-gray-600">Title Density:</span>
                        <p className="font-semibold">{result.title_density}%</p>
                      </div>
                      <div className="bg-gray-50 p-2 rounded">
                        <span className="text-gray-600">Meta Density:</span>
                        <p className="font-semibold">{result.meta_density}%</p>
                      </div>
                      <div className="bg-gray-50 p-2 rounded">
                        <span className="text-gray-600">H1 Density:</span>
                        <p className="font-semibold">{result.h1_density}%</p>
                      </div>
                      <div className="bg-gray-50 p-2 rounded">
                        <span className="text-gray-600">Content Density:</span>
                        <p className="font-semibold">{result.content_density}%</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Custom URL Comparison */}
              <div className="mt-6 border-t border-gray-200 pt-6">
                <h3 className="text-lg font-bold text-gray-900 mb-4">Compare with Custom URL</h3>
                <div className="flex gap-2">
                  <input
                    type="url"
                    value={customUrl}
                    onChange={(e) => setCustomUrl(e.target.value)}
                    placeholder="Enter your website URL"
                    className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
                  />
                  <button
                    onClick={handleScrapeCustom}
                    className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg transition"
                  >
                    Analyze
                  </button>
                </div>

                {customResult && (
                  <div className="mt-4 border border-blue-200 rounded-lg p-4 bg-blue-50">
                    <h4 className="font-semibold text-gray-900 mb-2">{customResult.title || 'Your Website'}</h4>
                    <p className="text-sm text-gray-600 mb-3">{customResult.meta_description || 'No description'}</p>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-xs">
                      <div className="bg-white p-2 rounded">
                        <span className="text-gray-600">Title Density:</span>
                        <p className="font-semibold">{customResult.title_density}%</p>
                      </div>
                      <div className="bg-white p-2 rounded">
                        <span className="text-gray-600">Meta Density:</span>
                        <p className="font-semibold">{customResult.meta_density}%</p>
                      </div>
                      <div className="bg-white p-2 rounded">
                        <span className="text-gray-600">H1 Density:</span>
                        <p className="font-semibold">{customResult.h1_density}%</p>
                      </div>
                      <div className="bg-white p-2 rounded">
                        <span className="text-gray-600">Content Density:</span>
                        <p className="font-semibold">{customResult.content_density}%</p>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Google Maps Results */}
      {mapsUrls.length > 0 && (
        <div className="border border-gray-200 rounded-lg p-6">
          <div className="mb-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">
              Google Maps Results
            </h2>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              <div>
                <span className="text-gray-600">Search Term:</span>
                <p className="font-semibold text-gray-900">{keyword}</p>
              </div>
              <div>
                <span className="text-gray-600">Location:</span>
                <p className="font-semibold text-gray-900">{location}</p>
              </div>
              <div>
                <span className="text-gray-600">Language:</span>
                <p className="font-semibold text-gray-900">EN</p>
              </div>
              <div>
                <span className="text-gray-600">Search Engine:</span>
                <p className="font-semibold text-gray-900">GOOGLE MAPS</p>
              </div>
            </div>
          </div>

          <div className="border-t border-gray-200 pt-6">
            <p className="text-gray-700 mb-4 font-medium">
              Click a link below to open it and start scraping:
            </p>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
              {mapsUrls.map((urlData, index) => (
                <button
                  key={index}
                  onClick={() => handleScrapeMaps(urlData.url)}
                  disabled={scrapingMaps}
                  className="flex flex-col items-center justify-center p-4 border-2 border-gray-300 rounded-lg hover:border-green-500 hover:bg-green-50 transition disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <svg className="w-8 h-8 mb-2" viewBox="0 0 24 24">
                    <path fill="#1A73E8" d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/>
                  </svg>
                  <span className="font-semibold text-gray-900">Page {urlData.page}</span>
                </button>
              ))}
            </div>
          </div>

          {scrapingMaps && (
            <div className="mt-6 text-center">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-green-600"></div>
              <p className="mt-2 text-gray-600">Scraping Maps results... This may take a few minutes.</p>
            </div>
          )}

          {mapsResults && mapsResults.results && (
            <div className="mt-6 border-t border-gray-200 pt-6">
              <h3 className="text-xl font-bold text-gray-900 mb-4">Scraped Results ({mapsResults.results.length} listings)</h3>
              <div className="space-y-4">
                {mapsResults.results.map((result: any, index: number) => (
                  <div key={index} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex justify-between items-start mb-2">
                      <h4 className="font-semibold text-gray-900">{result.name}</h4>
                      <span className="text-sm text-gray-500">Position: {result.position}</span>
                    </div>
                    <div className="flex items-center gap-4 mb-2 text-sm">
                      <span className="text-yellow-500">★ {result.rating}</span>
                      <span className="text-gray-600">({result.reviews} reviews)</span>
                    </div>
                    {result.website && (
                      <p className="text-sm text-blue-600 mb-2 truncate">{result.website}</p>
                    )}
                    {result.description && (
                      <p className="text-sm text-gray-600 mb-3">{result.description}</p>
                    )}
                    <div className="grid grid-cols-3 gap-2 text-xs">
                      <div className="bg-gray-50 p-2 rounded">
                        <span className="text-gray-600">Name Density:</span>
                        <p className="font-semibold">{result.densities?.name || 0}%</p>
                      </div>
                      <div className="bg-gray-50 p-2 rounded">
                        <span className="text-gray-600">Description Density:</span>
                        <p className="font-semibold">{result.densities?.description || 0}%</p>
                      </div>
                      <div className="bg-gray-50 p-2 rounded">
                        <span className="text-gray-600">Posts Density:</span>
                        <p className="font-semibold">{result.densities?.posts || 0}%</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

