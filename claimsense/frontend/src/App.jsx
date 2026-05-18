import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import ClaimPortal from './pages/ClaimPortal';
import Dashboard from './pages/Dashboard';
import TrackClaim from './pages/TrackClaim';

export default function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <Routes>
        <Route path="/" element={<ClaimPortal />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/track" element={<TrackClaim />} />
      </Routes>
    </BrowserRouter>
  );
}
