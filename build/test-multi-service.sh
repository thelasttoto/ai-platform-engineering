#!/bin/bash
# Quick test script for multi-service container
# This script helps build, run, and test the container

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_header() {
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}$1${NC}"
    echo -e "${GREEN}========================================${NC}"
}

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

IMAGE_NAME="caipe:test"
CONTAINER_NAME="caipe-all-services"
DOCKERFILE="build/Dockerfile.bullseyes.test"

# Build image
build_image() {
    print_header "Building Multi-Service Docker Image"
    docker build -f "$DOCKERFILE" -t "$IMAGE_NAME" .
    print_success "Image built successfully: $IMAGE_NAME"
}

# Run container
run_container() {
    print_header "Starting Multi-Service Container"
    
    # Stop and remove existing container if it exists
    docker rm -f "$CONTAINER_NAME" 2>/dev/null || true
    
    docker run -d \
        -p 8000:8000 \
        -p 8013:8013 \
        -p 18004:18004 \
        --name "$CONTAINER_NAME" \
        -v /var/tmp/caipe:/var/tmp/caipe \
        "$IMAGE_NAME"
    
    print_success "Container started: $CONTAINER_NAME"
    print_info "Services are starting up..."
    sleep 5
}

# Show logs
show_logs() {
    print_header "Container Logs"
    docker logs "$CONTAINER_NAME" --tail 50
}

# Show service logs
show_service_logs() {
    print_header "Service Logs"
    
    if docker exec "$CONTAINER_NAME" test -f /var/tmp/caipe/logs/multi_agents.log; then
        echo -e "${BLUE}=== multi_agents ===${NC}"
        docker exec "$CONTAINER_NAME" tail -20 /var/tmp/caipe/logs/multi_agents.log
    fi
    
    if docker exec "$CONTAINER_NAME" test -f /var/tmp/caipe/logs/devops_agent.log; then
        echo -e "${BLUE}=== devops_agent ===${NC}"
        docker exec "$CONTAINER_NAME" tail -20 /var/tmp/caipe/logs/devops_agent.log
    fi
    
    if docker exec "$CONTAINER_NAME" test -f /var/tmp/caipe/logs/mcp_devops.log; then
        echo -e "${BLUE}=== mcp_devops ===${NC}"
        docker exec "$CONTAINER_NAME" tail -20 /var/tmp/caipe/logs/mcp_devops.log
    fi
}

# Check services are running
check_services() {
    print_header "Checking Services"
    
    # Check multi_agents
    if curl -s -f http://localhost:8000/health > /dev/null 2>&1 || \
       curl -s http://localhost:8000 > /dev/null 2>&1; then
        print_success "multi_agents is running on port 8000"
    else
        print_error "multi_agents is not responding on port 8000"
    fi
    
    # Check devops agent
    if curl -s -f http://localhost:8013/health > /dev/null 2>&1 || \
       curl -s http://localhost:8013 > /dev/null 2>&1; then
        print_success "devops agent is running on port 8013"
    else
        print_error "devops agent is not responding on port 8013"
    fi
    
    # Check mcp_devops
    if curl -s -f http://localhost:18004/health > /dev/null 2>&1 || \
       curl -s http://localhost:18004 > /dev/null 2>&1; then
        print_success "mcp_devops is running on port 18004"
    else
        print_error "mcp_devops is not responding on port 18004"
    fi
    
    # Check container processes
    print_info "Container processes:"
    docker exec "$CONTAINER_NAME" ps aux | grep -E "python|PID" | grep -v grep
}

# Stop container
stop_container() {
    print_header "Stopping Container"
    docker stop "$CONTAINER_NAME"
    print_success "Container stopped"
}

# Remove container
remove_container() {
    print_header "Removing Container"
    docker rm -f "$CONTAINER_NAME" 2>/dev/null || true
    print_success "Container removed"
}

# Show container status
status() {
    print_header "Container Status"
    if docker ps | grep -q "$CONTAINER_NAME"; then
        print_success "Container is running"
        docker ps | grep "$CONTAINER_NAME"
    else
        print_error "Container is not running"
    fi
}

# Full test
full_test() {
    build_image
    run_container
    sleep 10
    show_logs
    check_services
    show_service_logs
    print_header "Test Complete"
    print_info "Container is running. Use '$0 stop' to stop it."
}

# Show usage
usage() {
    cat <<EOF
Multi-Service Container Test Script

Usage: $0 [COMMAND]

Commands:
    build           Build the Docker image
    run             Start the container
    logs            Show container logs
    service-logs    Show individual service logs
    check           Check if services are responding
    status          Show container status
    stop            Stop the container
    remove          Remove the container
    test            Build and run full test
    help            Show this help message

Examples:
    $0 build        # Build the image
    $0 run          # Start container
    $0 check        # Check services are running
    $0 logs         # View logs
    $0 stop         # Stop container

EOF
}

# Main script
main() {
    case "${1:-}" in
        build)
            build_image
            ;;
        run)
            run_container
            ;;
        logs)
            show_logs
            ;;
        service-logs)
            show_service_logs
            ;;
        check)
            check_services
            ;;
        status)
            status
            ;;
        stop)
            stop_container
            ;;
        remove)
            remove_container
            ;;
        test)
            full_test
            ;;
        help|--help|-h)
            usage
            ;;
        *)
            if [ -n "${1:-}" ]; then
                print_error "Unknown command: $1"
                echo ""
            fi
            usage
            exit 1
            ;;
    esac
}

# Run main
main "$@"
