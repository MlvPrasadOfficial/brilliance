import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, Eye, Check, X } from 'lucide-react';
import axios from 'axios';

interface UploadStatus {
  upload: boolean;
  pinecone: boolean;
  llm: boolean;
  embedCountBefore: number;
  embedCountAfter: number;
  processing: boolean;
}

const UploadCard: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string>('');
  const [showPreview, setShowPreview] = useState(false);
  const [status, setStatus] = useState<UploadStatus>({
    upload: false,
    pinecone: false,
    llm: false,
    embedCountBefore: 0,
    embedCountAfter: 0,
    processing: false,
  });

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      const uploadedFile = acceptedFiles[0];
      setFile(uploadedFile);
      
      if (uploadedFile.type.startsWith('text/') || uploadedFile.name.endsWith('.csv')) {
        const reader = new FileReader();
        reader.onload = (e) => {
          const content = e.target?.result as string;
          setPreview(content.substring(0, 500));
        };
        reader.readAsText(uploadedFile);
      }
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'text/plain': ['.txt'],
      'application/json': ['.json'],
    },
    maxFiles: 1,
  });

  const handleUpload = async () => {
    if (!file) return;

    setStatus(prev => ({ ...prev, processing: true }));

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post('/api/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (progressEvent) => {
          console.log('Upload progress:', progressEvent.progress);
        },
      });

      setStatus({
        upload: true,
        pinecone: response.data.pinecone_status,
        llm: response.data.llm_status,
        embedCountBefore: response.data.embed_count_before,
        embedCountAfter: response.data.embed_count_after,
        processing: false,
      });
    } catch (error) {
      console.error('Upload error:', error);
      setStatus(prev => ({ ...prev, processing: false }));
    }
  };

  return (
    <div className="glass-card p-6 h-[300px] flex flex-col">
      <div className="flex items-center mb-4">
        <Upload className="w-6 h-6 text-blue-400 mr-2" />
        <h2 className="text-xl font-semibold">Upload Your Data</h2>
      </div>

      <div
        {...getRootProps()}
        className={`flex-1 border-2 border-dashed rounded-xl p-4 flex flex-col items-center justify-center cursor-pointer transition-all
          ${isDragActive ? 'border-blue-400 bg-blue-400/10' : 'border-white/30 hover:border-white/50'}`}
      >
        <input {...getInputProps()} />
        {file ? (
          <div className="text-center">
            <FileText className="w-12 h-12 text-green-400 mx-auto mb-2" />
            <p className="text-sm">{file.name}</p>
            <p className="text-xs text-white/60">
              {(file.size / 1024).toFixed(2)} KB
            </p>
          </div>
        ) : (
          <div className="text-center">
            <Upload className="w-12 h-12 text-white/40 mx-auto mb-2" />
            <p className="text-sm text-white/70">
              {isDragActive ? 'Drop the file here' : 'Drag & drop or click to upload'}
            </p>
            <p className="text-xs text-white/50 mt-1">CSV, TXT, JSON</p>
          </div>
        )}
      </div>

      <div className="flex space-x-2 mt-4">
        <button
          onClick={() => setShowPreview(!showPreview)}
          disabled={!file}
          className="glass-button flex-1 flex items-center justify-center text-sm"
        >
          <Eye className="w-4 h-4 mr-2" />
          Preview
        </button>
        <button
          onClick={handleUpload}
          disabled={!file || status.processing}
          className="glass-button flex-1 flex items-center justify-center text-sm"
        >
          {status.processing ? 'Processing...' : 'Process'}
        </button>
      </div>

      {showPreview && preview && (
        <div className="mt-4 p-3 bg-black/30 rounded-lg max-h-32 overflow-auto scrollbar-thin">
          <pre className="text-xs text-white/70 font-mono">{preview}...</pre>
        </div>
      )}

      {status.upload && (
        <div className="mt-4 space-y-1">
          <StatusLine label="Upload" success={status.upload} />
          <StatusLine label="Pinecone" success={status.pinecone} />
          <StatusLine label="LLM" success={status.llm} />
          {status.embedCountAfter > 0 && (
            <p className="text-xs text-white/60">
              Embeddings: {status.embedCountBefore} → {status.embedCountAfter}
            </p>
          )}
        </div>
      )}
    </div>
  );
};

const StatusLine: React.FC<{ label: string; success: boolean }> = ({ label, success }) => (
  <div className="flex items-center space-x-2">
    {success ? (
      <Check className="w-3 h-3 text-green-400" />
    ) : (
      <X className="w-3 h-3 text-red-400" />
    )}
    <span className="text-xs text-white/70">{label}</span>
  </div>
);

export default UploadCard;