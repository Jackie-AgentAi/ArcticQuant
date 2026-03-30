#!/bin/bash
# ArcticQuant Docker 服务管理脚本
# 用法: ./docker-start.sh [start|stop|restart|status|logs]

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
COMPOSE_FILE="$SCRIPT_DIR/docker-compose.dev.yml"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查 Docker 和 Docker Compose
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose 未安装，请先安装 Docker Compose"
        exit 1
    fi
}

# 获取 docker-compose 命令
get_compose_cmd() {
    if command -v docker-compose &> /dev/null; then
        echo "docker-compose"
    else
        echo "docker compose"
    fi
}

# 启动服务
start_services() {
    print_info "启动 ArcticQuant 服务（Docker）..."
    check_docker
    
    cd "$SCRIPT_DIR"
    
    COMPOSE_CMD=$(get_compose_cmd)
    $COMPOSE_CMD -f "$COMPOSE_FILE" up -d
    
    print_info "等待服务启动..."
    sleep 5
    
    show_status
}

# 停止服务
stop_services() {
    print_info "停止 ArcticQuant 服务（Docker）..."
    check_docker
    
    cd "$SCRIPT_DIR"
    
    COMPOSE_CMD=$(get_compose_cmd)
    $COMPOSE_CMD -f "$COMPOSE_FILE" down
    
    print_info "所有服务已停止"
}

# 重启服务
restart_services() {
    print_info "重新启动 ArcticQuant 服务（Docker）..."
    stop_services
    sleep 2
    start_services
}

# 显示状态
show_status() {
    print_info "=== ArcticQuant 服务状态（Docker） ==="
    echo ""
    
    check_docker
    cd "$SCRIPT_DIR"
    
    COMPOSE_CMD=$(get_compose_cmd)
    $COMPOSE_CMD -f "$COMPOSE_FILE" ps
    
    echo ""
    print_info "服务访问地址:"
    echo "  后端API: http://localhost:8000"
    echo "  API文档: http://localhost:8000/docs"
    echo "  前端界面: http://172.16.10.3:3000"
    echo "  Flower监控: http://localhost:5555"
    echo ""
}

# 查看日志
show_logs() {
    local service=${1:-}
    check_docker
    cd "$SCRIPT_DIR"
    
    COMPOSE_CMD=$(get_compose_cmd)
    
    if [ -z "$service" ]; then
        print_info "显示所有服务日志（按 Ctrl+C 退出）..."
        $COMPOSE_CMD -f "$COMPOSE_FILE" logs -f
    else
        print_info "显示 $service 服务日志（按 Ctrl+C 退出）..."
        $COMPOSE_CMD -f "$COMPOSE_FILE" logs -f "$service"
    fi
}

# 主函数
main() {
    case "${1:-start}" in
        start)
            start_services
            ;;
        stop)
            stop_services
            ;;
        restart)
            restart_services
            ;;
        status)
            show_status
            ;;
        logs)
            show_logs "$2"
            ;;
        *)
            echo "用法: $0 {start|stop|restart|status|logs [service]}"
            echo ""
            echo "命令说明:"
            echo "  start   - 启动所有服务"
            echo "  stop    - 停止所有服务"
            echo "  restart - 重新启动所有服务"
            echo "  status  - 查看服务状态"
            echo "  logs    - 查看服务日志（可指定服务名，如: logs frontend）"
            exit 1
            ;;
    esac
}

main "$@"
