#!/bin/bash

set -e

echo "========================================="
echo "Development Server Setup"
echo "========================================="

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

install_dependencies() {
    echo "Installing dependencies..."
    
    if [ -f "package.json" ]; then
        npm install
    elif [ -f "requirements.txt" ]; then
        pip install -r requirements.txt
    elif [ -f "Cargo.toml" ]; then
        cargo build
    elif [ -f "go.mod" ]; then
        go mod download
    fi
    
    echo "Dependencies installed."
}

start_dev_server() {
    echo "Starting development server..."
    
    if [ -f "package.json" ]; then
        if grep -q '"dev"' package.json; then
            npm run dev &
        elif grep -q '"start"' package.json; then
            npm start &
        fi
    elif [ -f "requirements.txt" ]; then
        python app.py &
    elif [ -f "main.py" ]; then
        python main.py &
    fi
    
    SERVER_PID=$!
    echo "Server started with PID: $SERVER_PID"
    echo "$SERVER_PID" > .dev_server.pid
    
    sleep 3
    echo "Server should be running. Check http://localhost:3000 or http://localhost:8080"
}

stop_dev_server() {
    if [ -f ".dev_server.pid" ]; then
        PID=$(cat .dev_server.pid)
        if kill -0 "$PID" 2>/dev/null; then
            kill "$PID"
            echo "Server stopped."
        fi
        rm .dev_server.pid
    fi
}

case "${1:-start}" in
    start)
        install_dependencies
        start_dev_server
        ;;
    stop)
        stop_dev_server
        ;;
    restart)
        stop_dev_server
        install_dependencies
        start_dev_server
        ;;
    *)
        echo "Usage: $0 {start|stop|restart}"
        exit 1
        ;;
esac
