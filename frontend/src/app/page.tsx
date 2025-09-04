'use client';

import React from 'react';
import Navbar from '@/components/Navbar';
import UploadCard from '@/components/UploadCard';
import ChatBox from '@/components/ChatBox';
import AgentStatusCard from '@/components/AgentStatus';
import VisualizationArea from '@/components/VisualizationArea';

export default function Home() {
  return (
    <>
      <div className="min-h-screen p-4">
        <div className="max-w-7xl mx-auto">
          <Navbar />
          
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
            {/* Left Column */}
            <div className="space-y-6">
              <UploadCard />
              <ChatBox />
            </div>
            
            {/* Right Column */}
            <div className="h-[720px]">
              <AgentStatusCard />
            </div>
          </div>

          {/* Bottom Visualization Area */}
          <VisualizationArea />
        </div>
      </div>

      {/* Background Animation */}
      <div className="fixed inset-0 -z-10 overflow-hidden">
        <div className="absolute -top-1/2 -left-1/2 w-[200%] h-[200%] animate-gradient-xy bg-gradient-conic from-purple-800 via-blue-800 to-purple-800 opacity-30"></div>
        <div className="absolute inset-0 bg-gradient-to-t from-black via-transparent to-black"></div>
      </div>
    </>
  );
}