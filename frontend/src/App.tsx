import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Header from './components/layout/Header';
import Footer from './components/layout/Footer';
import Dashboard from './pages/Dashboard';
import Search from './pages/Search';
import ProviderDetail from './pages/ProviderDetail';
import Watchlist from './pages/Watchlist';
import GeoMap from './pages/GeoMap';
import CodeExplorer from './pages/CodeExplorer';
import StateComparison from './pages/StateComparison';
import Methodology from './pages/Methodology';
import './index.css';

export default function App() {
  return (
    <BrowserRouter>
      <div className="flex min-h-screen flex-col">
        <Header />
        <main className="flex-1">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/search" element={<Search />} />
            <Route path="/provider/:npi" element={<ProviderDetail />} />
            <Route path="/watchlist" element={<Watchlist />} />
            <Route path="/map" element={<GeoMap />} />
            <Route path="/codes" element={<CodeExplorer />} />
            <Route path="/states" element={<StateComparison />} />
            <Route path="/methodology" element={<Methodology />} />
          </Routes>
        </main>
        <Footer />
      </div>
    </BrowserRouter>
  );
}
