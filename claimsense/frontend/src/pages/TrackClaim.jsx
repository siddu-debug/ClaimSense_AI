import { useState } from 'react';
import { getClaimByNumber } from '../api';
import StatusBadge from '../components/StatusBadge';

export default function TrackClaim() {
  const [query, setQuery] = useState('');
  const [claim, setClaim] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const search = async () => {
    if (!query.trim()) return;
    setLoading(true); setError(''); setClaim(null);
    try {
      const res = await getClaimByNumber(query.trim().toUpperCase());
      setClaim(res.data);
    } catch {
      setError('Claim not found. Check your claim number.');
    }
    setLoading(false);
  };

  const fmtAmt = n => `₹${Number(n || 0).toLocaleString('en-IN')}`;

  return (
    <div className="min-h-screen flex items-start justify-center py-16 px-4" style={{ background: 'linear-gradient(135deg,#f0f4ff,#e8f4fd)' }}>
      <div className="max-w-lg w-full">
        <div className="text-center mb-8">
          <div className="text-4xl mb-3">🔍</div>
          <h1 className="text-2xl font-bold text-gray-800">Track Your Claim</h1>
          <p className="text-gray-400 text-sm mt-1">Enter your claim number to see the status</p>
        </div>

        <div className="flex gap-3 mb-6">
          <input
            className="flex-1 px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-blue-400 text-sm bg-white"
            placeholder="e.g. CLM-202403-A1B2C3"
            value={query}
            onChange={e => setQuery(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && search()}
          />
          <button onClick={search} disabled={loading} className="px-6 py-3 rounded-xl text-white font-semibold text-sm disabled:opacity-60" style={{ background: '#00B4D8' }}>
            {loading ? '...' : 'Search'}
          </button>
        </div>

        {error && <div className="p-4 bg-red-50 border border-red-200 rounded-xl text-red-600 text-sm text-center">{error}</div>}

        {claim && (
          <div className="bg-white rounded-2xl shadow-lg p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="font-black text-blue-600">{claim.claim_number}</div>
              <StatusBadge status={claim.status} />
            </div>
            <div className="space-y-3">
              {[
                ['Claimant', claim.claimant_name],
                ['Type', claim.claim_type === 'motor' ? '🚗 Motor' : '🏥 Health'],
                ['Claimed Amount', fmtAmt(claim.claim_amount)],
                ['AI Recommendation', claim.ai_recommendation?.toUpperCase()],
                ['Recommended Payout', fmtAmt(claim.recommended_payout)],
              ].map(([k, v]) => (
                <div key={k} className="flex justify-between py-2 border-b border-gray-50 text-sm">
                  <span className="text-gray-400">{k}</span>
                  <span className="font-semibold text-gray-800">{v}</span>
                </div>
              ))}
            </div>
            <div className="mt-4 p-4 bg-blue-50 rounded-xl">
              <div className="text-xs font-bold text-blue-600 mb-1">🤖 AI VERDICT</div>
              <p className="text-sm text-gray-600">{claim.ai_summary}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
