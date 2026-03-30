#!/bin/bash
# ArcticQuant 服务管理脚本
# 用法: ./start.sh [start|stop|restart|status]

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_PID_FILE="$SCRIPT_DIR/.backend.pid"
FRONTEND_PID_FILE="$SCRIPT_DIR/.frontend.pid"
BACKEND_LOG_FILE="$SCRIPT_DIR/logs/backend.log"
FRONTEND_LOG_FILE="$SCRIPT_DIR/logs/frontend.log"

# 创建日志目录
mkdir -p "$SCRIPT_DIR/logs"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 打印带颜色的消息
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查进程是否运行
is_process_running() {
    local pid=$1
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
        return 0
    else
        return 1
    fi
}

# 启动后端服务
start_backend() {
    if [ -f "$BACKEND_PID_FILE" ]; then
        local pid=$(cat "$BACKEND_PID_FILE")
        if is_process_running "$pid"; then
            print_warn "后端服务已在运行 (PID: $pid)"
            return 0
        else
            rm -f "$BACKEND_PID_FILE"
        fi
    fi

    print_info "启动后端服务..."
    cd "$SCRIPT_DIR"
    
    # 激活conda环境并启动服务
    source $(conda info --base)/etc/profile.d/conda.sh
    conda activate arcticquant
    
    nohup uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload > "$BACKEND_LOG_FILE" 2>&1 &
    local pid=$!
    echo $pid > "$BACKEND_PID_FILE"
    
    # 等待服务启动
    sleep 3
    if is_process_running "$pid"; then
        print_info "后端服务已启动 (PID: $pid, 端口: 8000)"
        print_info "后端日志: $BACKEND_LOG_FILE"
        return 0
    else
        print_error "后端服务启动失败，请查看日志: $BACKEND_LOG_FILE"
        rm -f "$BACKEND_PID_FILE"
        return 1
    fi
}

# 启动前端服务
start_frontend() {
    if [ -f "$FRONTEND_PID_FILE" ]; then
        local pid=$(cat "$FRONTEND_PID_FILE")
        if is_process_running "$pid"; then
            print_warn "前端服务已在运行 (PID: $pid)"
            return 0
        else
            rm -f "$FRONTEND_PID_FILE"
        fi
    fi

    print_info "启动前端服务..."
    cd "$SCRIPT_DIR/frontend"
    
    # 设置代理环境变量
    export http_proxy="http://10.8.1.238:8888"
    export https_proxy="http://10.8.1.238:8888"
    export HTTP_PROXY="http://10.8.1.238:8888"
    export HTTPS_PROXY="http://10.8.1.238:8888"
    
    nohup env http_proxy="$http_proxy" https_proxy="$https_proxy" HTTP_PROXY="$HTTP_PROXY" HTTPS_PROXY="$HTTPS_PROXY" npm run dev > "$FRONTEND_LOG_FILE" 2>&1 &
    local pid=$!
    echo $pid > "$FRONTEND_PID_FILE"
    
    # 等待服务启动
    sleep 3
    if is_process_running "$pid"; then
        print_info "前端服务已启动 (PID: $pid, 端口: 3000)"
        print_info "前端访问地址: http://172.16.10.3:3000"
        print_info "前端日志: $FRONTEND_LOG_FILE"
        return 0
    else
        print_error "前端服务启动失败，请查看日志: $FRONTEND_LOG_FILE"
        rm -f "$FRONTEND_PID_FILE"
        return 1
    fi
}

# 停止后端服务
stop_backend() {
    if [ ! -f "$BACKEND_PID_FILE" ]; then
        print_warn "后端服务未运行"
        return 0
    fi

    local pid=$(cat "$BACKEND_PID_FILE")
    if is_process_running "$pid"; then
        print_info "停止后端服务 (PID: $pid)..."
        kill "$pid" 2>/dev/null || true
        
        # 等待进程结束
        local count=0
        while is_process_running "$pid" && [ $count -lt 10 ]; do
            sleep 1
            count=$((count + 1))
        done
        
        if is_process_running "$pid"; then
            print_warn "强制停止后端服务..."
            kill -9 "$pid" 2>/dev/null || true
        fi
        
        rm -f "$BACKEND_PID_FILE"
        print_info "后端服务已停止"
    else
        print_warn "后端服务进程不存在，清理PID文件"
        rm -f "$BACKEND_PID_FILE"
    fi
}

# 停止前端服务
stop_frontend() {
    if [ ! -f "$FRONTEND_PID_FILE" ]; then
        print_warn "前端服务未运行"
        return 0
    fi

    local pid=$(cat "$FRONTEND_PID_FILE")
    if is_process_running "$pid"; then
        print_info "停止前端服务 (PID: $pid)..."
        # 查找所有相关的node进程（vite可能启动子进程）
        pkill -P "$pid" 2>/dev/null || true
        kill "$pid" 2>/dev/null || true
        
        # 等待进程结束
        local count=0
        while is_process_running "$pid" && [ $count -lt 10 ]; do
            sleep 1
            count=$((count + 1))
        done
        
        if is_process_running "$pid"; then
            print_warn "强制停止前端服务..."
            kill -9 "$pid" 2>/dev/null || true
        fi
        
        rm -f "$FRONTEND_PID_FILE"
        print_info "前端服务已停止"
    else
        print_warn "前端服务进程不存在，清理PID文件"
        rm -f "$FRONTEND_PID_FILE"
    fi
}

# 显示服务状态
show_status() {
    echo ""
    print_info "=== ArcticQuant 服务状态 ==="
    echo ""
    
    # 后端状态
    if [ -f "$BACKEND_PID_FILE" ]; then
        local backend_pid=$(cat "$BACKEND_PID_FILE")
        if is_process_running "$backend_pid"; then
            echo -e "后端服务: ${GREEN}运行中${NC} (PID: $backend_pid)"
            if command -v curl >/dev/null 2>&1; then
                if curl -s http://localhost:8000/health >/dev/null 2>&1; then
                    echo -e "  健康检查: ${GREEN}正常${NC}"
                    echo -e "  访问地址: http://localhost:8000"
                    echo -e "  API文档: http://localhost:8000/docs"
                else
                    echo -e "  健康检查: ${YELLOW}异常${NC}"
                fi
            fi
        else
            echo -e "后端服务: ${RED}已停止${NC} (PID文件存在但进程不存在)"
            rm -f "$BACKEND_PID_FILE"
        fi
    else
        echo -e "后端服务: ${RED}未运行${NC}"
    fi
    
    echo ""
    
    # 前端状态
    if [ -f "$FRONTEND_PID_FILE" ]; then
        local frontend_pid=$(cat "$FRONTEND_PID_FILE")
        if is_process_running "$frontend_pid"; then
            echo -e "前端服务: ${GREEN}运行中${NC} (PID: $frontend_pid)"
            if command -v curl >/dev/null 2>&1; then
                if curl -s http://172.16.10.3:3000 >/dev/null 2>&1; then
                    echo -e "  健康检查: ${GREEN}正常${NC}"
                    echo -e "  访问地址: http://172.16.10.3:3000"
                else
                    echo -e "  健康检查: ${YELLOW}异常${NC}"
                    echo -e "  访问地址: http://172.16.10.3:3000"
                fi
            else
                echo -e "  访问地址: http://172.16.10.3:3000"
            fi
        else
            echo -e "前端服务: ${RED}已停止${NC} (PID文件存在但进程不存在)"
            rm -f "$FRONTEND_PID_FILE"
        fi
    else
        echo -e "前端服务: ${RED}未运行${NC}"
    fi
    
    echo ""
    print_info "日志文件:"
    echo "  后端: $BACKEND_LOG_FILE"
    echo "  前端: $FRONTEND_LOG_FILE"
    echo ""
}

# 主函数
main() {
    case "${1:-start}" in
        start)
            print_info "启动 ArcticQuant 服务..."
            start_backend
            start_frontend
            sleep 2
            show_status
            ;;
        stop)
            print_info "停止 ArcticQuant 服务..."
            stop_backend
            stop_frontend
            print_info "所有服务已停止"
            ;;
        restart)
            print_info "重新启动 ArcticQuant 服务..."
            stop_backend
            stop_frontend
            sleep 2
            start_backend
            start_frontend
            sleep 2
            show_status
            ;;
        status)
            show_status
            ;;
        *)
            echo "用法: $0 {start|stop|restart|status}"
            echo ""
            echo "命令说明:"
            echo "  start   - 启动前后端服务"
            echo "  stop    - 停止前后端服务"
            echo "  restart - 重新启动前后端服务"
            echo "  status  - 查看服务状态"
            exit 1
            ;;
    esac
}

main "$@"
