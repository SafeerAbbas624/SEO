'use client';

import { useEffect, useState } from 'react';
import { useAuth } from '@/lib/auth-context';
import { useRouter } from 'next/navigation';
import Navigation from '@/components/Navigation';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000';

export default function SheetsCheckerPage() {
  const { user, loading } = useAuth();
  const router = useRouter();
  const [authorized, setAuthorized] = useState(false);
  const [sheets, setSheets] = useState<any[]>([]);
  const [inputSheetId, setInputSheetId] = useState('');
  const [outputSheetId, setOutputSheetId] = useState('');
  const [inputHeaders, setInputHeaders] = useState<string[]>([]);
  const [outputHeaders, setOutputHeaders] = useState<string[]>([]);
  const [inputColumn, setInputColumn] = useState('');
  const [outputColumn, setOutputColumn] = useState('');
  const [checking, setChecking] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!loading && !user) {
      router.push('/signin');
    }
  }, [user, loading, router]);

  const handleAuthorize = async () => {
    try {
      const response = await fetch(`${API_URL}/api/sheets/auth-url`, {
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

  const fetchSheets = async () => {
    try {
      const response = await fetch(`${API_URL}/api/sheets/list-sheets`, {
        credentials: 'include',
      });
      const data = await response.json();
      
      if (response.ok) {
        setSheets(data.sheets);
        setAuthorized(true);
      }
    } catch (err: any) {
      setError(err.message);
    }
  };

  const fetchHeaders = async (sheetId: string, type: 'input' | 'output') => {
    try {
      const response = await fetch(`${API_URL}/api/sheets/get-headers`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify({ sheet_id: sheetId }),
      });

      const data = await response.json();

      if (response.ok) {
        if (type === 'input') {
          setInputHeaders(data.headers);
        } else {
          setOutputHeaders(data.headers);
        }
      }
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleCheckLinks = async () => {
    if (!inputSheetId || !outputSheetId || !inputColumn || !outputColumn) {
      setError('Please fill in all fields');
      return;
    }

    setChecking(true);
    setError('');
    setResult(null);

    try {
      const response = await fetch(`${API_URL}/api/sheets/check-links`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify({
          input_sheet_id: inputSheetId,
          output_sheet_id: outputSheetId,
          input_column: inputColumn,
          output_column: outputColumn,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Failed to check links');
      }

      setResult(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setChecking(false);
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
        <div className="max-w-4xl mx-auto">
          <div className="bg-white rounded-lg shadow-md p-6 mb-6">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              Google Sheets Link Checker
            </h1>
            <p className="text-gray-600">
              Check links from Google Sheets and report errors
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            {!authorized ? (
              <div className="text-center py-12">
                <p className="text-gray-600 mb-6">
                  Connect your Google account to access Google Sheets
                </p>
                <button
                  onClick={handleAuthorize}
                  className="px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg transition"
                >
                  Authorize with Google
                </button>
                <button
                  onClick={fetchSheets}
                  className="ml-4 px-6 py-3 bg-green-600 hover:bg-green-700 text-white font-semibold rounded-lg transition"
                >
                  Check Authorization
                </button>
              </div>
            ) : (
              <div className="space-y-6">
                <p className="text-sm text-gray-500">
                  Full implementation with sheet selection and link checking coming soon...
                </p>
              </div>
            )}

            {error && (
              <div className="mt-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
                {error}
              </div>
            )}

            {result && (
              <div className="mt-4 bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded">
                {result.message}
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

