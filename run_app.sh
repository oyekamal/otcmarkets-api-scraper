#!/bin/bash
#
# OTC Markets Application Startup Script
# This script starts both the API server and frontend in one command
#

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
API_PORT=5000
FRONTEND_PORT=3000
LOG_DIR="logs"
API_LOG="$LOG_DIR/api_server.log"
FRONTEND_LOG="$LOG_DIR/frontend.log"

# Print header
print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
}

# Print step
print_step() {
    echo -e "${GREEN}▶${NC} $1"
}

# Print error
print_error() {
    echo -e "${RED}✗ ERROR:${NC} $1"
}

# Print warning
print_warning() {
    echo -e "${YELLOW}⚠ WARNING:${NC} $1"
}

# Print success
print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

# Check if port is in use
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        return 0  # Port is in use
    else
        return 1  # Port is free
    fi
}

# Kill process on port
kill_port() {
    local port=$1
    local pid=$(lsof -ti:$port)
    if [ ! -z "$pid" ]; then
        echo -e "  Killing process $pid on port $port..."
        kill -9 $pid 2>/dev/null || true
        sleep 1
    fi
}

# Cleanup function
cleanup() {
    echo ""
    print_header "Shutting Down"
    
    if [ ! -z "$API_PID" ]; then
        print_step "Stopping API server (PID: $API_PID)..."
        kill $API_PID 2>/dev/null || true
    fi
    
    if [ ! -z "$FRONTEND_PID" ]; then
        print_step "Stopping frontend (PID: $FRONTEND_PID)..."
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    
    # Kill any remaining processes on our ports
    kill_port $API_PORT
    kill_port $FRONTEND_PORT
    
    print_success "Shutdown complete"
    exit 0
}

# Set up trap for cleanup
trap cleanup SIGINT SIGTERM EXIT

# Main script
main() {
    print_header "OTC Markets Application Startup"
    
    # Create logs directory
    mkdir -p "$LOG_DIR"
    
    # Check Python
    print_step "Checking Python..."
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed"
        exit 1
    fi
    print_success "Python 3 found: $(python3 --version)"
    
    # Check Node.js
    print_step "Checking Node.js..."
    if ! command -v node &> /dev/null; then
        print_error "Node.js is not installed"
        exit 1
    fi
    print_success "Node.js found: $(node --version)"
    
    # Check database
    print_step "Checking database..."
    if [ ! -f "otc_stocks.db" ]; then
        print_warning "Database not found. Run otc_advanced_scraper.py first to populate data."
    else
        DB_SIZE=$(du -h otc_stocks.db | cut -f1)
        print_success "Database found: $DB_SIZE"
    fi
    
    # Check Python dependencies
    print_step "Checking Python dependencies..."
    python3 -c "import flask, flask_cors, bs4, requests" 2>/dev/null
    if [ $? -ne 0 ]; then
        print_warning "Some Python packages missing. Installing..."
        pip3 install -r requirements.txt --quiet
    fi
    print_success "Python dependencies OK"
    
    # Check frontend dependencies
    print_step "Checking frontend dependencies..."
    if [ ! -d "frontend/node_modules" ]; then
        print_warning "Frontend dependencies not installed. Installing..."
        cd frontend
        npm install --silent
        cd ..
    fi
    print_success "Frontend dependencies OK"
    
    # Clear ports if needed
    if check_port $API_PORT; then
        print_warning "Port $API_PORT is already in use"
        kill_port $API_PORT
    fi
    
    if check_port $FRONTEND_PORT; then
        print_warning "Port $FRONTEND_PORT is already in use"
        kill_port $FRONTEND_PORT
    fi
    
    # Start API server
    print_header "Starting API Server"
    print_step "Starting Flask API on port $API_PORT..."
    
    export FLASK_HOST=0.0.0.0
    export FLASK_DEBUG=False
    
    python3 api_server.py > "$API_LOG" 2>&1 &
    API_PID=$!
    
    echo -e "  PID: $API_PID"
    echo -e "  Log: $API_LOG"
    
    # Wait for API to start
    sleep 3
    
    if ! ps -p $API_PID > /dev/null; then
        print_error "API server failed to start. Check logs: $API_LOG"
        tail -20 "$API_LOG"
        exit 1
    fi
    
    # Test API
    if curl -s http://localhost:$API_PORT/api/health > /dev/null; then
        print_success "API server is running at http://localhost:$API_PORT"
    else
        print_error "API server is not responding"
        exit 1
    fi
    
    # Start frontend
    print_header "Starting Frontend"
    print_step "Starting Vite dev server on port $FRONTEND_PORT..."
    
    cd frontend
    npm run dev > "../$FRONTEND_LOG" 2>&1 &
    FRONTEND_PID=$!
    cd ..
    
    echo -e "  PID: $FRONTEND_PID"
    echo -e "  Log: $FRONTEND_LOG"
    
    # Wait for frontend to start
    sleep 5
    
    if ! ps -p $FRONTEND_PID > /dev/null; then
        print_error "Frontend failed to start. Check logs: $FRONTEND_LOG"
        tail -20 "$FRONTEND_LOG"
        exit 1
    fi
    
    print_success "Frontend is running at http://localhost:$FRONTEND_PORT"
    
    # Print summary
    print_header "Application Running"
    echo ""
    echo -e "  ${GREEN}✓${NC} API Server:  ${BLUE}http://localhost:$API_PORT${NC}"
    echo -e "  ${GREEN}✓${NC} Frontend:    ${BLUE}http://localhost:$FRONTEND_PORT${NC}"
    echo ""
    echo -e "  API Endpoints:"
    echo -e "    • GET  /api/health"
    echo -e "    • GET  /api/stocks"
    echo -e "    • GET  /api/stocks/<symbol>"
    echo -e "    • GET  /api/stocks/<symbol>/filings"
    echo -e "    • GET  /api/stocks/<symbol>/debt"
    echo -e "    • POST /api/stocks/<symbol>/refresh"
    echo -e "    • GET  /api/stats"
    echo ""
    echo -e "  Logs:"
    echo -e "    • API:      $API_LOG"
    echo -e "    • Frontend: $FRONTEND_LOG"
    echo ""
    echo -e "${YELLOW}Press Ctrl+C to stop all services${NC}"
    echo ""
    
    # Keep script running
    wait
}

# Run main
main
