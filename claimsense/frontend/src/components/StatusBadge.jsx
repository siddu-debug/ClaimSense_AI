const STATUS_CONFIG = {
  submitted:     { label: 'Submitted',     bg: 'bg-blue-100',   text: 'text-blue-700',   dot: 'bg-blue-500' },
  under_review:  { label: 'Under Review',  bg: 'bg-yellow-100', text: 'text-yellow-700', dot: 'bg-yellow-500' },
  fraud_flagged: { label: 'Fraud Flagged', bg: 'bg-red-100',    text: 'text-red-700',    dot: 'bg-red-500' },
  ai_approved:   { label: 'AI Approved',   bg: 'bg-green-100',  text: 'text-green-700',  dot: 'bg-green-500' },
  ai_rejected:   { label: 'AI Rejected',   bg: 'bg-red-100',    text: 'text-red-700',    dot: 'bg-red-500' },
  escalated:     { label: 'Escalated',     bg: 'bg-purple-100', text: 'text-purple-700', dot: 'bg-purple-500' },
  settled:       { label: 'Settled',       bg: 'bg-gray-100',   text: 'text-gray-700',   dot: 'bg-gray-500' },
};

export default function StatusBadge({ status }) {
  const cfg = STATUS_CONFIG[status] || STATUS_CONFIG['submitted'];
  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold ${cfg.bg} ${cfg.text}`}>
      <span className={`w-1.5 h-1.5 rounded-full ${cfg.dot}`} />
      {cfg.label}
    </span>
  );
}
