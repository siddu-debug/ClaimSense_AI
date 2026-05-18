import { useState } from 'react';
import { submitClaim } from '../api';

const steps = ['Personal Info', 'Claim Details', 'Review & Submit'];

const inputCls = "w-full px-3 py-2.5 rounded-lg border border-gray-200 focus:outline-none focus:ring-2 text-sm bg-white";
const ring = "focus:ring-blue-400";

export default function ClaimPortal() {
  const [step, setStep] = useState(0);
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(null);
  const [error, setError] = useState('');

  const [form, setForm] = useState({
    claimant_name: '', claimant_email: '', claimant_phone: '',
    claim_type: 'motor', policy_number: '', incident_date: '',
    incident_description: '', claim_amount: '',
    days_since_policy: 365, num_previous_claims: 0, amount_to_premium_ratio: 1.0,
  });

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const next = () => { setError(''); setStep(s => Math.min(s + 1, 2)); };
  const prev = () => setStep(s => Math.max(s - 1, 0));

  const validate = () => {
    if (step === 0) {
      if (!form.claimant_name) return 'Name is required';
      if (!form.claimant_email.includes('@')) return 'Valid email required';
    }
    if (step === 1) {
      if (!form.policy_number) return 'Policy number required';
      if (!form.incident_date) return 'Incident date required';
      if (!form.incident_description || form.incident_description.length < 20)
        return 'Please describe the incident (min 20 chars)';
      if (!form.claim_amount || Number(form.claim_amount) <= 0)
        return 'Valid claim amount required';
    }
    return '';
  };

  const handleNext = () => {
    const err = validate();
    if (err) { setError(err); return; }
    next();
  };

  const handleSubmit = async () => {
    setLoading(true);
    setError('');
    try {
      const payload = { ...form, claim_amount: Number(form.claim_amount) };
      const res = await submitClaim(payload);
      setSubmitted(res.data);
    } catch (e) {
      setError(e.response?.data?.detail || 'Submission failed. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  if (submitted) return <SuccessScreen claim={submitted} onNew={() => { setSubmitted(null); setStep(0); setForm({ claimant_name:'',claimant_email:'',claimant_phone:'',claim_type:'motor',policy_number:'',incident_date:'',incident_description:'',claim_amount:'',days_since_policy:365,num_previous_claims:0,amount_to_premium_ratio:1.0 }); }} />;

  return (
    <div className="min-h-screen py-10 px-4" style={{ background: 'linear-gradient(135deg,#f0f4ff 0%,#e8f4fd 100%)' }}>
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold mb-1" style={{ color: '#0A1628' }}>File an Insurance Claim</h1>
          <p className="text-gray-500 text-sm">AI-powered processing — get a decision in minutes</p>
        </div>

        {/* Stepper */}
        <div className="flex items-center justify-center gap-0 mb-8">
          {steps.map((s, i) => (
            <div key={i} className="flex items-center">
              <div className="flex flex-col items-center">
                <div className={`w-9 h-9 rounded-full flex items-center justify-center text-sm font-bold transition-all ${i < step ? 'text-white' : i === step ? 'text-white' : 'bg-gray-200 text-gray-400'}`}
                  style={i <= step ? { background: '#00B4D8' } : {}}>
                  {i < step ? '✓' : i + 1}
                </div>
                <div className={`text-xs mt-1 font-medium ${i === step ? 'text-blue-600' : 'text-gray-400'}`}>{s}</div>
              </div>
              {i < steps.length - 1 && (
                <div className={`w-20 h-0.5 mx-2 mb-4 ${i < step ? '' : 'bg-gray-200'}`}
                  style={i < step ? { background: '#00B4D8' } : {}} />
              )}
            </div>
          ))}
        </div>

        {/* Form Card */}
        <div className="bg-white rounded-2xl shadow-lg p-8">
          {error && <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-600 text-sm">{error}</div>}

          {step === 0 && (
            <div className="space-y-5">
              <h2 className="text-lg font-semibold text-gray-800 mb-4">Personal Information</h2>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Full Name *</label>
                <input className={`${inputCls} ${ring}`} value={form.claimant_name} onChange={e => set('claimant_name', e.target.value)} placeholder="Priya Sharma" />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Email *</label>
                  <input type="email" className={`${inputCls} ${ring}`} value={form.claimant_email} onChange={e => set('claimant_email', e.target.value)} placeholder="you@example.com" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Phone</label>
                  <input className={`${inputCls} ${ring}`} value={form.claimant_phone} onChange={e => set('claimant_phone', e.target.value)} placeholder="9876543210" />
                </div>
              </div>
            </div>
          )}

          {step === 1 && (
            <div className="space-y-5">
              <h2 className="text-lg font-semibold text-gray-800 mb-4">Claim Details</h2>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Claim Type *</label>
                  <select className={`${inputCls} ${ring}`} value={form.claim_type} onChange={e => set('claim_type', e.target.value)}>
                    <option value="motor">🚗 Motor Insurance</option>
                    <option value="health">🏥 Health Insurance</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Policy Number *</label>
                  <input className={`${inputCls} ${ring}`} value={form.policy_number} onChange={e => set('policy_number', e.target.value)} placeholder="POL-2024-XXXX" />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Incident Date *</label>
                  <input type="date" className={`${inputCls} ${ring}`} value={form.incident_date} onChange={e => set('incident_date', e.target.value)} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Claim Amount (₹) *</label>
                  <input type="number" className={`${inputCls} ${ring}`} value={form.claim_amount} onChange={e => set('claim_amount', e.target.value)} placeholder="50000" />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Incident Description *</label>
                <textarea rows={4} className={`${inputCls} ${ring}`} value={form.incident_description} onChange={e => set('incident_description', e.target.value)} placeholder="Describe what happened in detail..." />
              </div>
              <details className="border border-gray-100 rounded-lg p-3">
                <summary className="text-sm text-gray-500 cursor-pointer">Additional info (optional)</summary>
                <div className="grid grid-cols-3 gap-3 mt-3">
                  <div>
                    <label className="block text-xs text-gray-600 mb-1">Policy Age (days)</label>
                    <input type="number" className={`${inputCls} ${ring}`} value={form.days_since_policy} onChange={e => set('days_since_policy', Number(e.target.value))} />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-600 mb-1">Previous Claims</label>
                    <input type="number" className={`${inputCls} ${ring}`} value={form.num_previous_claims} onChange={e => set('num_previous_claims', Number(e.target.value))} min={0} max={10} />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-600 mb-1">Amount/Premium Ratio</label>
                    <input type="number" className={`${inputCls} ${ring}`} value={form.amount_to_premium_ratio} onChange={e => set('amount_to_premium_ratio', Number(e.target.value))} step={0.1} />
                  </div>
                </div>
              </details>
            </div>
          )}

          {step === 2 && (
            <div>
              <h2 className="text-lg font-semibold text-gray-800 mb-4">Review Your Claim</h2>
              <div className="space-y-3">
                {[
                  ['Claimant', form.claimant_name],
                  ['Email', form.claimant_email],
                  ['Phone', form.claimant_phone || '—'],
                  ['Claim Type', form.claim_type === 'motor' ? '🚗 Motor' : '🏥 Health'],
                  ['Policy Number', form.policy_number],
                  ['Incident Date', form.incident_date],
                  ['Claim Amount', `₹${Number(form.claim_amount).toLocaleString('en-IN')}`],
                ].map(([k, v]) => (
                  <div key={k} className="flex justify-between py-2 border-b border-gray-50">
                    <span className="text-sm text-gray-500 font-medium">{k}</span>
                    <span className="text-sm text-gray-800 font-semibold">{v}</span>
                  </div>
                ))}
                <div className="pt-2">
                  <div className="text-sm text-gray-500 font-medium mb-1">Description</div>
                  <p className="text-sm text-gray-700 bg-gray-50 rounded-lg p-3">{form.incident_description}</p>
                </div>
              </div>
              <div className="mt-5 p-4 rounded-xl" style={{ background: 'linear-gradient(135deg,#e0f7fa,#e8f5e9)' }}>
                <div className="flex items-center gap-2 text-sm font-medium text-gray-700">
                  <span>🤖</span> Our AI will analyze your claim instantly and provide a decision within seconds.
                </div>
              </div>
            </div>
          )}

          {/* Navigation buttons */}
          <div className="flex justify-between mt-8">
            {step > 0
              ? <button onClick={prev} className="px-5 py-2.5 rounded-xl border border-gray-200 text-gray-600 text-sm font-medium hover:bg-gray-50">← Back</button>
              : <div />}
            {step < 2
              ? <button onClick={handleNext} className="px-6 py-2.5 rounded-xl text-white text-sm font-semibold" style={{ background: '#00B4D8' }}>Continue →</button>
              : <button onClick={handleSubmit} disabled={loading} className="px-6 py-2.5 rounded-xl text-white text-sm font-semibold disabled:opacity-60" style={{ background: '#00B4D8' }}>
                  {loading ? '⏳ Submitting...' : '🚀 Submit Claim'}
                </button>}
          </div>
        </div>
      </div>
    </div>
  );
}

function SuccessScreen({ claim, onNew }) {
  const recMap = { approve: { color: '#10B981', icon: '✅', label: 'Approved' }, reject: { color: '#EF4444', icon: '❌', label: 'Rejected' }, escalate: { color: '#7C3AED', icon: '⚠️', label: 'Under Review' } };
  const rec = recMap[claim.ai_recommendation] || recMap.escalate;

  return (
    <div className="min-h-screen flex items-center justify-center py-10 px-4" style={{ background: 'linear-gradient(135deg,#f0f4ff,#e8f4fd)' }}>
      <div className="max-w-lg w-full bg-white rounded-2xl shadow-xl p-8 text-center">
        <div className="text-5xl mb-4">{rec.icon}</div>
        <h2 className="text-2xl font-bold mb-1" style={{ color: rec.color }}>Claim {rec.label}</h2>
        <p className="text-gray-500 text-sm mb-6">AI analysis complete</p>

        <div className="bg-gray-50 rounded-xl p-5 text-left space-y-3 mb-6">
          <div className="flex justify-between"><span className="text-gray-500 text-sm">Claim Number</span><span className="font-bold text-blue-600">{claim.claim_number}</span></div>
          <div className="flex justify-between"><span className="text-gray-500 text-sm">Fraud Risk</span><span className={`font-semibold text-sm ${claim.fraud_flagged ? 'text-red-500' : 'text-green-500'}`}>{claim.fraud_flagged ? '⚠️ Flagged' : '✅ Clear'} ({(claim.fraud_score * 100).toFixed(1)}%)</span></div>
          <div className="flex justify-between"><span className="text-gray-500 text-sm">AI Confidence</span><span className="font-semibold text-sm">{(claim.ai_confidence * 100).toFixed(0)}%</span></div>
          {claim.recommended_payout > 0 && <div className="flex justify-between"><span className="text-gray-500 text-sm">Recommended Payout</span><span className="font-bold text-green-600">₹{claim.recommended_payout.toLocaleString('en-IN')}</span></div>}
        </div>

        <div className="bg-blue-50 rounded-xl p-4 text-left mb-6">
          <p className="text-xs text-gray-500 font-semibold mb-1">AI SUMMARY</p>
          <p className="text-sm text-gray-700">{claim.ai_summary}</p>
        </div>

        <button onClick={onNew} className="w-full py-3 rounded-xl text-white font-semibold" style={{ background: '#00B4D8' }}>Submit Another Claim</button>
      </div>
    </div>
  );
}
