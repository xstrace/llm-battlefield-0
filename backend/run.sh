#!/bin/bash
#
# LLM Battlefield - 便捷运行脚本
# 
# 用法:
#   ./run.sh              生成所有结果
#   ./run.sh --parallel   并行生成 (更快)
#   ./run.sh --check      检查结果状态
#   ./run.sh --help       显示帮助
#

set -e

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 检查 Python 虚拟环境
check_venv() {
    if [ ! -d "venv" ]; then
        echo -e "${YELLOW}⚠ Virtual environment not found. Creating...${NC}"
        python3 -m venv venv
        echo -e "${GREEN}✓ Virtual environment created${NC}"
    fi
}

# 激活虚拟环境
activate_venv() {
    source venv/bin/activate
}

# 检查依赖
check_deps() {
    if ! python -c "import fastapi" 2>/dev/null; then
        echo -e "${YELLOW}⚠ Dependencies not installed. Installing...${NC}"
        pip install -r requirements.txt -q
        echo -e "${GREEN}✓ Dependencies installed${NC}"
    fi
}

# 检查 .env 文件
check_env() {
    if [ ! -f ".env" ]; then
        echo -e "${RED}❌ Error: .env file not found${NC}"
        echo -e "   Please create .env with your OpenRouter API key:"
        echo -e "   ${CYAN}echo 'OPENROUTER_API_KEY=your_key_here' > .env${NC}"
        exit 1
    fi
}

# 显示帮助
show_help() {
    echo -e "${CYAN}LLM Battlefield - Result Generator${NC}"
    echo ""
    echo "Usage: ./run.sh [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  (no args)     Generate all results (questions run sequentially)"
    echo "  --parallel    Generate with all questions in parallel (faster)"
    echo "  --check       Check if results exist and show summary"
    echo "  --help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  ./run.sh              # Normal generation"
    echo "  ./run.sh --parallel   # Faster parallel generation"
    echo "  ./run.sh --check      # Check current results"
}

# 主逻辑
main() {
    # 处理帮助参数
    if [ "$1" == "--help" ] || [ "$1" == "-h" ]; then
        show_help
        exit 0
    fi

    echo -e "${CYAN}🔧 Setting up environment...${NC}"
    
    check_venv
    activate_venv
    check_deps
    check_env
    
    echo -e "${GREEN}✓ Environment ready${NC}"
    echo ""
    
    # 运行生成脚本
    python generate.py "$@"
}

main "$@"

