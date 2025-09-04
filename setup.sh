#!/bin/bash

echo "🚀 Setting up Agentic Brilliance..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check for required tools
check_requirement() {
    if ! command -v $1 &> /dev/null; then
        echo -e "${RED}❌ $1 is not installed${NC}"
        return 1
    else
        echo -e "${GREEN}✓ $1 is installed${NC}"
        return 0
    fi
}

echo "Checking requirements..."
check_requirement "node"
check_requirement "npm"
check_requirement "python3"
check_requirement "pip"
check_requirement "docker"

# Setup backend
echo -e "\n${YELLOW}Setting up backend...${NC}"
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo -e "${YELLOW}Creating .env file...${NC}"
    cat > .env << EOL
# Pinecone Configuration
PINECONE_API_KEY=your-pinecone-api-key
PINECONE_ENVIRONMENT=your-pinecone-environment
PINECONE_INDEX_NAME=agentic-brilliance

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# LangSmith Configuration  
LANGSMITH_API_KEY=your-langsmith-api-key
LANGSMITH_PROJECT=agentic-brilliance

# MCP Configuration
MCP_ENABLED=true

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=true
EOL
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}⚠️  Please update .env with your API keys${NC}"
fi

# Create uploads directory
mkdir -p uploads

cd ..

# Setup frontend
echo -e "\n${YELLOW}Setting up frontend...${NC}"
cd frontend
npm install

cd ..

# Check for Ollama
echo -e "\n${YELLOW}Checking Ollama...${NC}"
if command -v ollama &> /dev/null; then
    echo -e "${GREEN}✓ Ollama is installed${NC}"
    echo "Pulling llama2 model (this may take a while)..."
    ollama pull llama2
else
    echo -e "${RED}❌ Ollama is not installed${NC}"
    echo "Please install Ollama from https://ollama.ai"
fi

echo -e "\n${GREEN}✨ Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Update backend/.env with your API keys"
echo "2. Install Ollama if not already installed"
echo "3. Run the application:"
echo "   - Backend: cd backend && python main.py"
echo "   - Frontend: cd frontend && npm run dev"
echo "   - Or use Docker: docker-compose up --build"
echo ""
echo "Access the application at http://localhost:3000"