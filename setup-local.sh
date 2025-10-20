#!/bin/bash

# EVIA Local Development Setup Script
# This script sets up a local development environment with PostgreSQL database

set -e  # Exit on any error

echo "🚀 Setting up EVIA local development environment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if PostgreSQL is installed
check_postgresql() {
    print_status "Checking PostgreSQL installation..."
    if ! command -v psql &> /dev/null; then
        print_error "PostgreSQL is not installed. Please install it first:"
        echo "  brew install postgresql@17"
        echo "  brew services start postgresql@17"
        exit 1
    fi
    print_success "PostgreSQL is installed"
}

# Check if PostgreSQL service is running
check_postgresql_running() {
    print_status "Checking if PostgreSQL service is running..."
    if ! brew services list | grep -q "postgresql.*started"; then
        print_warning "PostgreSQL service is not running. Starting it..."
        brew services start postgresql@17
        sleep 3
    fi
    print_success "PostgreSQL service is running"
}

# Create local database
create_database() {
    print_status "Creating local database 'evia_local'..."
    
    # Check if database already exists
    if psql -lqt | cut -d \| -f 1 | grep -qw evia_local; then
        print_warning "Database 'evia_local' already exists"
        read -p "Do you want to drop and recreate it? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            print_status "Dropping existing database..."
            dropdb evia_local || true
            print_status "Creating new database..."
            createdb evia_local
            print_success "Database 'evia_local' created successfully"
        else
            print_status "Using existing database 'evia_local'"
        fi
    else
        createdb evia_local
        print_success "Database 'evia_local' created successfully"
    fi
}

# Create local environment file for backend
create_backend_env() {
    print_status "Creating local environment file for backend..."
    
    cat > EVIA-backend/.env << EOF
# Local Development Environment Variables
DATABASE_URL=postgresql+asyncpg://$(whoami)@localhost:5432/evia_local
REDIS_URL=redis://localhost:6379/
DB_NAME=evia_local
DB_USER=$(whoami)
DB_PASSWORD=
DB_PORT=5432
DEBUG=True
SECRET_KEY=local-development-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEEPGRAM_API_KEY=your-deepgram-api-key-here
GROQ_API_KEY=your-groq-api-key-here
GROQ_MODEL=llama-3.3-70b-versatile
FRONTEND_URL=http://localhost:8080
BACKEND_WS_PORT=5001
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=debug
RELOAD=true
EOF
    
    print_success "Backend environment file created at EVIA-backend/.env"
}

# Create local environment file for frontend
create_frontend_env() {
    print_status "Creating local environment file for frontend..."
    
    cat > EVIA-frontend/.env << EOF
# Local Development Environment Variables
VITE_BACKEND_URL=http://localhost:8000
VITE_BACKEND_PORT=
VITE_WS_URL=ws://localhost:8000
EOF
    
    print_success "Frontend environment file created at EVIA-frontend/.env"
}

# Install Python dependencies
install_python_deps() {
    print_status "Installing Python dependencies..."
    cd EVIA-backend
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        print_status "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment and install dependencies
    print_status "Activating virtual environment and installing dependencies..."
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    
    cd ..
    print_success "Python dependencies installed"
}

# Run database migrations
run_migrations() {
    print_status "Running database migrations..."
    cd EVIA-backend
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Set environment variables for migration
    export DATABASE_URL="postgresql+asyncpg://$(whoami)@localhost:5432/evia_local"
    
    # Run migrations
    alembic upgrade head
    
    cd ..
    print_success "Database migrations completed"
}

# Install Node.js dependencies
install_node_deps() {
    print_status "Installing Node.js dependencies..."
    cd EVIA-frontend
    npm install
    cd ..
    print_success "Node.js dependencies installed"
}

# Create startup scripts
create_startup_scripts() {
    print_status "Creating startup scripts..."
    
    # Backend startup script
    cat > start-backend.sh << 'EOF'
#!/bin/bash
echo "🚀 Starting EVIA Backend..."
cd EVIA-backend
source venv/bin/activate
export DATABASE_URL="postgresql+asyncpg://$(whoami)@localhost:5432/evia_local"
export REDIS_URL="redis://localhost:6379/"
export DEBUG=True
export SECRET_KEY="local-development-secret-key-change-in-production"
export ALGORITHM="HS256"
export ACCESS_TOKEN_EXPIRE_MINUTES=30
export DEEPGRAM_API_KEY="your-deepgram-api-key-here"
export GROQ_API_KEY="your-groq-api-key-here"
export GROQ_MODEL="llama-3.3-70b-versatile"
export FRONTEND_URL="http://localhost:8080"
export BACKEND_WS_PORT=5001
export HOST=0.0.0.0
export PORT=8000
export LOG_LEVEL=debug
export RELOAD=true
python run_server.py
EOF

    # Frontend startup script
    cat > start-frontend.sh << 'EOF'
#!/bin/bash
echo "🚀 Starting EVIA Frontend..."
cd EVIA-frontend
npm run dev
EOF

    # Redis startup script
    cat > start-redis.sh << 'EOF'
#!/bin/bash
echo "🚀 Starting Redis..."
redis-server
EOF

    # Make scripts executable
    chmod +x start-backend.sh start-frontend.sh start-redis.sh
    
    print_success "Startup scripts created"
}

# Main setup function
main() {
    echo "=========================================="
    echo "  EVIA Local Development Setup"
    echo "=========================================="
    echo
    
    check_postgresql
    check_postgresql_running
    create_database
    create_backend_env
    create_frontend_env
    install_python_deps
    run_migrations
    install_node_deps
    create_startup_scripts
    
    echo
    echo "=========================================="
    print_success "Setup completed successfully!"
    echo "=========================================="
    echo
    echo "Next steps:"
    echo "1. Update API keys in EVIA-backend/.env:"
    echo "   - DEEPGRAM_API_KEY"
    echo "   - GROQ_API_KEY"
    echo
    echo "2. Start the services:"
    echo "   - Redis: ./start-redis.sh (in a separate terminal)"
    echo "   - Backend: ./start-backend.sh (in a separate terminal)"
    echo "   - Frontend: ./start-frontend.sh (in a separate terminal)"
    echo
    echo "3. Access the application:"
    echo "   - Frontend: http://localhost:8080"
    echo "   - Backend API: http://localhost:8000"
    echo "   - API Docs: http://localhost:8000/docs"
    echo
    print_warning "Don't forget to update the API keys in the .env files!"
}

# Run main function
main "$@"
