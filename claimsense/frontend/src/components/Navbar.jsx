import { Link, useLocation } from 'react-router-dom';

export default function Navbar() {
  const loc = useLocation();
  const isPortal = loc.pathname === '/';
  const isDash = loc.pathname === '/dashboard';

  return (
    <nav style={{ background: '#0A1628' }} className="px-6 py-3 flex items-center justify-between shadow-lg">
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ background: '#00B4D8' }}>
          <span className="text-white font-black text-sm">CS</span>
        </div>
        <div>
          <div className="text-white font-bold text-lg leading-none">ClaimSense AI</div>
          <div className="text-xs" style={{ color: '#94A3B8' }}>Insurance Claims Automation</div>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <Link to="/"
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${isPortal
            ? 'text-white' : 'text-gray-400 hover:text-white'}`}
          style={isPortal ? { background: '#00B4D8' } : {}}>
          🏠 Claim Portal
        </Link>
        <Link to="/dashboard"
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${isDash
            ? 'text-white' : 'text-gray-400 hover:text-white'}`}
          style={isDash ? { background: '#00B4D8' } : {}}>
          📊 Adjuster Dashboard
        </Link>
        <Link to="/track"
          className="px-4 py-2 rounded-lg text-sm font-medium text-gray-400 hover:text-white transition-all">
          🔍 Track Claim
        </Link>
      </div>
    </nav>
  );
}
