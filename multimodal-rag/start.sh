#!/bin/bash

echo "🚀 Starting Multimodal RAG Application..."
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Check if .env exists
if [ ! -f "backend/.env" ]; then
    echo "⚠️  No .env file found. Creating from template..."
    cp backend/.env.example backend/.env
    echo "📝 Please edit backend/.env and add your OPENAI_API_KEY"
    echo "   Then run this script again."
    exit 1
fi

# Check if OPENAI_API_KEY is set
if ! grep -q "OPENAI_API_KEY=sk-" backend/.env; then
    echo "⚠️  OPENAI_API_KEY not set in backend/.env"
    echo "📝 Please add your OpenAI API key to backend/.env"
    exit 1
fi

echo "✅ Prerequisites check passed"
echo ""

# Start services
echo "🐳 Starting Docker containers..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

echo ""
echo "✅ Application started successfully!"
echo ""
echo "📍 Access points:"
echo "   Frontend: http://localhost:5173"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo "   Milvus: http://localhost:19530"
echo ""
echo "📚 To index documents:"
echo "   1. Place PDF files in backend/data/documents/"
echo "   2. Run: docker-compose exec backend python index_documents.py"
echo ""
echo "🛑 To stop:"
echo "   docker-compose down"
echo ""
echo "📋 View logs:"
echo "   docker-compose logs -f"