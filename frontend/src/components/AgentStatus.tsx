import React, { useEffect, useState } from 'react';
import { Activity, CheckCircle, XCircle, Clock, AlertCircle } from 'lucide-react';
import { io, Socket } from 'socket.io-client';

interface AgentStatus {
  name: string;
  status: 'pending' | 'processing' | 'completed' | 'error';
  message?: string;
  timestamp?: Date;
  progress?: number;
}

const AgentStatusCard: React.FC = () => {
  const [agents, setAgents] = useState<AgentStatus[]>([
    { name: 'Data Agent', status: 'pending' },
    { name: 'Profile Agent', status: 'pending' },
    { name: 'Planning Agent', status: 'pending' },
    { name: 'Visualization Agent', status: 'pending' },
    { name: 'Insights Agent', status: 'pending' },
    { name: 'Critique Agent', status: 'pending' },
    { name: 'Debate Agent', status: 'pending' },
    { name: 'Export Agent', status: 'pending' },
  ]);
  const [socket, setSocket] = useState<Socket | null>(null);
  const [currentResponse, setCurrentResponse] = useState<string>('');

  useEffect(() => {
    const newSocket = io('http://localhost:8000', {
      path: '/ws/socket.io',
      transports: ['websocket'],
    });

    newSocket.on('connect', () => {
      console.log('Connected to WebSocket');
    });

    newSocket.on('agent_update', (data: any) => {
      setAgents(prev => 
        prev.map(agent => 
          agent.name === data.agent_name 
            ? { ...agent, status: data.status, message: data.message, timestamp: new Date() }
            : agent
        )
      );

      if (data.response) {
        setCurrentResponse(data.response);
      }
    });

    newSocket.on('disconnect', () => {
      console.log('Disconnected from WebSocket');
    });

    setSocket(newSocket);

    return () => {
      newSocket.close();
    };
  }, []);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-4 h-4 text-green-400" />;
      case 'processing':
        return <Clock className="w-4 h-4 text-blue-400 animate-spin" />;
      case 'error':
        return <XCircle className="w-4 h-4 text-red-400" />;
      default:
        return <AlertCircle className="w-4 h-4 text-gray-400" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'border-green-400/30 bg-green-400/10';
      case 'processing':
        return 'border-blue-400/30 bg-blue-400/10 animate-pulse';
      case 'error':
        return 'border-red-400/30 bg-red-400/10';
      default:
        return 'border-gray-400/30 bg-gray-400/5';
    }
  };

  return (
    <div className="glass-card p-6 h-full flex flex-col">
      <div className="flex items-center mb-4">
        <Activity className="w-6 h-6 text-green-400 mr-2" />
        <h2 className="text-xl font-semibold">Agent Pipeline Status</h2>
      </div>

      <div className="grid grid-cols-2 gap-3 mb-4">
        {agents.map((agent, index) => (
          <div
            key={agent.name}
            className={`px-3 py-2 rounded-lg border transition-all duration-300 ${getStatusColor(agent.status)}`}
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium">{agent.name}</span>
              {getStatusIcon(agent.status)}
            </div>
            {agent.message && (
              <p className="text-xs text-white/60 mt-1 truncate">{agent.message}</p>
            )}
            {agent.progress !== undefined && (
              <div className="mt-1 h-1 bg-white/10 rounded-full overflow-hidden">
                <div
                  className="h-full bg-blue-400 transition-all duration-500"
                  style={{ width: `${agent.progress}%` }}
                />
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="flex-1 bg-black/30 rounded-lg p-4 overflow-y-auto scrollbar-thin">
        <h3 className="text-sm font-medium mb-2 text-white/70">Current Response</h3>
        {currentResponse ? (
          <pre className="text-xs text-white/80 whitespace-pre-wrap font-mono">
            {currentResponse}
          </pre>
        ) : (
          <p className="text-xs text-white/40 italic">Waiting for agent response...</p>
        )}
      </div>

      <div className="mt-4 flex justify-between items-center">
        <div className="flex items-center space-x-2">
          <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
          <span className="text-xs text-white/60">Pipeline Active</span>
        </div>
        <button className="text-xs glass-button py-1 px-3">
          Export Results
        </button>
      </div>
    </div>
  );
};

export default AgentStatusCard;