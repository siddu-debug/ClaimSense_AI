import { useState, useEffect, useCallback } from 'react';
import { listClaims, getStats, updateStatus, reanalyzeClaim } from '../api';
import StatusBadge from '../components/StatusBadge';

const STATUSES = ['all', 'ai_approved', 'fraud_flagged', 'ai_rejected', 'escalated', 'submitted'];

export default function Dashboard() {
  const [claims, setClaims] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');
  const [typeFilter, setTypeFilter] = useState('all');
  const [selected, setSelected] = useState(null);
  const [reanalyzing, setReanalyzing] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const params = {};
      if (filter !== 'all') params.status = filter;
      if (typeFilter !== 'all') params.claim_type = typeFilter;
      const [cRes, sRes] = await Promise.all([listClaims(params), getStats()]);
      setClaims(cRes.data);
      setStats(sRes.data);
    } catch {}
    setLoading(false);
  }, [filter, typeFilter]);

  useEffect(() => { load(); }, [load]);

  const handleSettle = async (id) => {
    await updateStatus(id, 'settled');
    load();
    if (selected?.id === id) setSelected(prev => ({ ...prev, status: 'settled' }));
  };

  const handleReanalyze = async (id) => {
    setReanalyzing(true);
    const res = await reanalyzeClaim(id);
    setSelected(res.data);
    load();
    setReanalyzing(false);
  };

  const fmtAmt = (n) => `₹${Number(n || 0).toLocaleString('en-IN')}`;
  const fmtDate = (d) => d ? new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—';

  return (
    <div className="min-h-screen" style={{ background: '#f0f4ff' }}>
      {/* Stats Bar */}
      {stats && (
        <div style={{ background: '#0A1628' }} className="px-6 py-5">
          <div className="max-w-7xl mx-auto grid grid-cols-2 md:grid-cols-6 gap-4">
            {[
              { label: 'Total Claims', value: stats.total, color: '#00B4D8' },
              { label: 'AI Approved', value: stats.approved, color: '#10B981' },
              { label: 'Fraud Flagged', value: stats.fraud_flagged, color: '#EF4444' },
              { label: 'Escalated', value: stats.escalated, color: '#7C3AED' },
              { label: 'Total Value', value: fmtAmt(stats.total_amount), color: '#F4A261' },
              { label: 'Avg Fraud Risk', value: `${((stats.avg_fraud_score || 0) * 100).toFixed(1)}%`, color: stats.avg_fraud_score > 0.3 ? '#EF4444' : '#10B981' },
            ].map(s => (
              <div key={s.label} className="text-center">
                <div className="text-2xl font-black" style={{ color: s.color }}>{s.value}</div>
                <div className="text-xs mt-0.5" style={{ color: '#94A3B8' }}>{s.label}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="max-w-7xl mx-auto px-6 py-6 flex gap-6">
        {/* Claims List */}
        <div className="flex-1 min-w-0">
          {/* Filters */}
          <div className="flex gap-3 mb-5 flex-wrap">
            <select className="px-3 py-2 rounded-lg border border-gray-200 text-sm bg-white text-gray-700" value={filter} onChange={e => setFilter(e.target.value)}>
              {STATUSES.map(s => <option key={s} value={s}>{s === 'all' ? 'All Statuses' : s.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}</option>)}
            </select>
            <select className="px-3 py-2 rounded-lg border border-gray-200 text-sm bg-white text-gray-700" value={typeFilter} onChange={e => setTypeFilter(e.target.value)}>
              <option value="all">All Types</option>
              <option value="motor">🚗 Motor</option>
              <option value="health">🏥 Health</option>
            </select>
            <button onClick={load} className="px-4 py-2 rounded-lg text-sm font-medium text-white" style={{ background: '#00B4D8' }}>↻ Refresh</button>
            <span className="ml-auto text-sm text-gray-400 self-center">{claims.length} claims</span>
          </div>

          {loading ? (
            <div className="text-center py-20 text-gray-400">Loading claims...</div>
          ) : claims.length === 0 ? (
            <div className="text-center py-20 text-gray-400">No claims found.</div>
          ) : (
            <div className="space-y-3">
              {claims.map(c => (
                <div key={c.id} onClick={() => setSelected(c)}
                  className={`bg-white rounded-xl p-4 cursor-pointer transition-all hover:shadow-md border-2 ${selected?.id === c.id ? 'border-blue-400' : 'border-transparent'}`}>
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="font-bold text-blue-600 text-sm">{c.claim_number}</span>
                        <span className="text-xs px-2 py-0.5 rounded-full bg-gray-100 text-gray-500">{c.claim_type === 'motor' ? '🚗 Motor' : '🏥 Health'}</span>
                        <StatusBadge status={c.status} />
                      </div>
                      <div className="text-sm font-medium text-gray-800 mt-1">{c.claimant_name}</div>
                      <div className="text-xs text-gray-400 mt-0.5">{fmtDate(c.created_at)}</div>
                    </div>
                    <div className="text-right shrink-0">
                      <div className="font-bold text-gray-800">{fmtAmt(c.claim_amount)}</div>
                      <div className={`text-xs font-semibold mt-0.5 ${c.fraud_score > 0.55 ? 'text-red-500' : c.fraud_score > 0.3 ? 'text-yellow-500' : 'text-green-500'}`}>
                        Fraud: {(c.fraud_score * 100).toFixed(0)}%
                      </div>
                    </div>
                  </div>
                  <div className="mt-2 text-xs text-gray-500 line-clamp-1">{c.ai_summary || '—'}</div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Detail Panel */}
        {selected && (
          <div className="w-80 shrink-0">
            <div className="bg-white rounded-2xl shadow-lg p-5 sticky top-4">
              <div className="flex items-center justify-between mb-4">
                <div className="font-bold text-blue-600 text-sm">{selected.claim_number}</div>
                <button onClick={() => setSelected(null)} className="text-gray-400 hover:text-gray-600 text-lg leading-none">×</button>
              </div>

              <StatusBadge status={selected.status} />

              <div className="mt-4 space-y-2.5">
                {[
                  ['Claimant', selected.claimant_name],
                  ['Email', selected.claimant_email],
                  ['Type', selected.claim_type === 'motor' ? '🚗 Motor' : '🏥 Health'],
                  ['Policy', selected.policy_number],
                  ['Incident', fmtDate(selected.incident_date)],
                  ['Claimed', fmtAmt(selected.claim_amount)],
                  ['Recommended Payout', fmtAmt(selected.recommended_payout)],
                ].map(([k, v]) => (
                  <div key={k} className="flex justify-between text-sm">
                    <span className="text-gray-400">{k}</span>
                    <span className="font-medium text-gray-700 text-right max-w-[55%]">{v}</span>
                  </div>
                ))}
              </div>

              {/* Fraud Meter */}
              <div className="mt-4">
                <div className="flex justify-between text-xs text-gray-500 mb-1">
                  <span>Fraud Risk</span>
                  <span className={selected.fraud_flagged ? 'text-red-500 font-bold' : 'text-green-500'}>{(selected.fraud_score * 100).toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-100 rounded-full h-2">
                  <div className="h-2 rounded-full transition-all" style={{ width: `${selected.fraud_score * 100}%`, background: selected.fraud_score > 0.55 ? '#EF4444' : selected.fraud_score > 0.3 ? '#F59E0B' : '#10B981' }} />
                </div>
              </div>

              {/* AI Confidence */}
              <div className="mt-3">
                <div className="flex justify-between text-xs text-gray-500 mb-1">
                  <span>AI Confidence</span>
                  <span className="text-blue-500">{(selected.ai_confidence * 100).toFixed(0)}%</span>
                </div>
                <div className="w-full bg-gray-100 rounded-full h-2">
                  <div className="h-2 rounded-full bg-blue-400" style={{ width: `${selected.ai_confidence * 100}%` }} />
                </div>
              </div>

              {/* AI Summary */}
              <div className="mt-4 p-3 bg-blue-50 rounded-xl">
                <div className="text-xs font-semibold text-blue-600 mb-1">🤖 AI SUMMARY</div>
                <p className="text-xs text-gray-600 leading-relaxed">{selected.ai_summary}</p>
              </div>

              {/* Description */}
              <div className="mt-3 p-3 bg-gray-50 rounded-xl">
                <div className="text-xs font-semibold text-gray-500 mb-1">INCIDENT</div>
                <p className="text-xs text-gray-600 leading-relaxed">{selected.incident_description}</p>
              </div>

              {/* Actions */}
              <div className="mt-5 space-y-2">
                {selected.status !== 'settled' && (
                  <button onClick={() => handleSettle(selected.id)} className="w-full py-2.5 rounded-xl text-white text-sm font-semibold" style={{ background: '#10B981' }}>
                    ✅ Mark as Settled
                  </button>
                )}
                <button onClick={() => handleReanalyze(selected.id)} disabled={reanalyzing} className="w-full py-2.5 rounded-xl text-sm font-semibold border border-blue-300 text-blue-600 disabled:opacity-60">
                  {reanalyzing ? '⏳ Analyzing...' : '🤖 Re-run AI Analysis'}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
