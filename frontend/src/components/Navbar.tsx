import React from 'react';
import { FileSpreadsheet } from 'lucide-react';

const Navbar: React.FC = () => {
  return (
    <nav className="glass-card px-8 py-4 mb-8">
      <div className="flex items-center justify-between max-w-7xl mx-auto">
        <div className="flex items-center space-x-4">
          <div className="relative">
            <FileSpreadsheet className="w-10 h-10 text-blue-400" />
            <div className="absolute -inset-1 bg-blue-400/20 blur-lg rounded-full"></div>
          </div>
          <h1 className="text-3xl font-bold gradient-text">
            Agentic Brilliance
          </h1>
        </div>
        <div className="flex items-center space-x-6">
          <div className="flex items-center space-x-2">
            <div className="status-indicator status-success"></div>
            <span className="text-sm text-white/70">System Online</span>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;