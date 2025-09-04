# Agentic Brilliance 🚀

An advanced AI-powered data analysis platform featuring multi-agent systems, modern glassmorphism UI, and real-time processing capabilities.

## 🌟 Features

- **8 Specialized AI Agents** connected via LangGraph
- **Modern Glassmorphism UI** with TypeScript and React
- **Real-time WebSocket Updates** for agent status tracking
- **RAG Integration** with Pinecone vector database
- **Local LLM Support** via Ollama
- **Multiple Export Formats** (JSON, CSV, HTML, Markdown)
- **LangSmith Tracing** for monitoring and debugging

## 🏗️ Architecture

### Frontend (TypeScript + Next.js)
- Glassmorphism design with Tailwind CSS
- Real-time WebSocket connections
- Interactive data visualizations (D3.js/Chart.js)
- Responsive 2-column layout

### Backend (Python + FastAPI)
- Asynchronous request handling
- WebSocket server for real-time updates
- File processing pipeline
- Multi-agent orchestration

### Agent Pipeline
1. **Data Agent** → Handles file upload and processing
2. **Profile Agent** → Analyzes data structure and quality
3. **Planning Agent** → Routes to visualization or insights
4. **Visualization/Insights Agent** → Generates charts or analysis
5. **Critique Agent** → Evaluates the response quality
6. **Debate Agent** → Synthesizes final output
7. **Export Agent** → Formats results for download

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.10+
- Docker & Docker Compose (optional)
- Ollama (for local LLM)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd PROJECT_CLAUDE_AUG30
```

2. **Setup Backend**
```bash
cd backend
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your API keys
```

3. **Setup Frontend**
```bash
cd frontend
npm install
```

4. **Install Ollama and pull model**
```bash
# Install from https://ollama.ai
ollama pull llama2
```

### Running the Application

#### Development Mode

**Backend:**
```bash
cd backend
python main.py
```

**Frontend:**
```bash
cd frontend
npm run dev
```

#### Using Docker

```bash
docker-compose up --build
```

Access the application at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📋 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
# Pinecone
PINECONE_API_KEY=your-pinecone-api-key
PINECONE_ENVIRONMENT=your-environment
PINECONE_INDEX_NAME=agentic-brilliance

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# LangSmith (Optional)
LANGSMITH_API_KEY=your-langsmith-key
LANGSMITH_PROJECT=agentic-brilliance

# MCP
MCP_ENABLED=true
```

## 📁 Project Structure

```
PROJECT_CLAUDE_AUG30/
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/        # Next.js pages
│   │   └── styles/       # CSS styles
│   └── package.json
│
├── backend/               # FastAPI backend
│   ├── agents/           # Agent implementations
│   ├── api/             # API routes
│   ├── core/            # Core configuration
│   ├── services/        # External services
│   └── main.py
│
├── docker-compose.yml    # Docker orchestration
└── README.md
```

## 🎨 UI Components

- **Navbar**: Glassmorphism header with CSV icon
- **Upload Card**: Drag-and-drop file upload
- **Chat Box**: RAG-powered chat interface
- **Agent Status**: Real-time pipeline monitoring
- **Visualization Area**: Dynamic charts and graphs

## 🤖 Agent Details

| Agent | Purpose | Key Features |
|-------|---------|--------------|
| Data Agent | Data ingestion | File validation, Pinecone upload, embedding generation |
| Profile Agent | Data analysis | Statistical profiling, quality assessment |
| Planning Agent | Query routing | Intent analysis, path selection |
| Visualization Agent | Chart creation | Chart type selection, configuration |
| Insights Agent | Deep analysis | Pattern detection, recommendations |
| Critique Agent | Quality check | Response evaluation, improvements |
| Debate Agent | Synthesis | Conflict resolution, final output |
| Export Agent | Output formatting | Multiple formats, download preparation |

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest tests/

# Frontend tests
cd frontend
npm test
```

## 📈 Performance Optimization

- Implement caching for embeddings
- Use batch processing for large files
- Enable GPU acceleration for Ollama
- Configure Pinecone pod type for production

## 🔒 Security

- API key management via environment variables
- File upload validation and sanitization
- CORS configuration for production
- Rate limiting on API endpoints

## 🚢 Deployment

### Production Considerations

1. Use production-grade database for session storage
2. Configure SSL/TLS certificates
3. Set up monitoring and logging
4. Implement backup strategies
5. Scale horizontally with Kubernetes

### Cloud Deployment

The application can be deployed on:
- AWS (ECS, EKS)
- Google Cloud (GKE, Cloud Run)
- Azure (AKS, Container Instances)
- Heroku (with Docker)

## 📚 API Documentation

Once running, access the interactive API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- LangChain for agent orchestration
- Pinecone for vector storage
- Ollama for local LLM support
- Next.js for the frontend framework
- FastAPI for the backend framework

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Check the documentation
- Review the API docs

---

Built with ❤️ for showcasing advanced AI engineering capabilities.