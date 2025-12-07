#!/bin/bash
#
# LLM Battlefield - GitHub Pages 部署脚本
#
# 用法:
#   ./deploy.sh           部署到 GitHub Pages
#   ./deploy.sh --help    显示帮助
#
# 前提条件:
#   1. 已经 git init 并关联到 GitHub 仓库
#   2. 已经生成了结果 (cd backend && ./run.sh)
#

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
DIM='\033[2m'
NC='\033[0m'

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 显示帮助
show_help() {
    echo -e "${CYAN}${BOLD}LLM Battlefield - GitHub Pages 部署脚本${NC}"
    echo ""
    echo "用法: ./deploy.sh [OPTIONS]"
    echo ""
    echo "选项:"
    echo "  (无参数)      部署到 GitHub Pages"
    echo "  --help        显示此帮助信息"
    echo ""
    echo "部署流程:"
    echo "  1. 检查是否有生成的结果"
    echo "  2. 构建前端"
    echo "  3. 部署到 gh-pages 分支"
    echo ""
    echo "前提条件:"
    echo "  • Git 仓库已初始化并关联到 GitHub"
    echo "  • 已运行 'cd backend && ./run.sh' 生成结果"
    echo ""
    echo "首次部署后，请在 GitHub 仓库设置中:"
    echo "  Settings → Pages → Source → 选择 'gh-pages' 分支"
}

# 检查 git
check_git() {
    if [ ! -d ".git" ]; then
        echo -e "${RED}❌ 错误: 不是 Git 仓库${NC}"
        echo -e "   请先运行: ${CYAN}git init${NC}"
        exit 1
    fi
    
    # 检查是否有远程仓库
    if ! git remote get-url origin &>/dev/null; then
        echo -e "${RED}❌ 错误: 没有关联远程仓库${NC}"
        echo -e "   请先运行: ${CYAN}git remote add origin <your-repo-url>${NC}"
        exit 1
    fi
}

# 检查结果文件
check_results() {
    if [ ! -f "frontend/public/results.json" ]; then
        echo -e "${RED}❌ 错误: 没有找到生成的结果${NC}"
        echo -e "   请先运行: ${CYAN}cd backend && ./run.sh${NC}"
        exit 1
    fi
    
    if [ ! -f "frontend/public/config.json" ]; then
        echo -e "${RED}❌ 错误: 没有找到配置文件${NC}"
        echo -e "   请先运行: ${CYAN}cd backend && ./run.sh${NC}"
        exit 1
    fi
}

# 检查 Node.js
check_node() {
    if ! command -v node &>/dev/null; then
        echo -e "${RED}❌ 错误: Node.js 未安装${NC}"
        exit 1
    fi
    
    if ! command -v npm &>/dev/null; then
        echo -e "${RED}❌ 错误: npm 未安装${NC}"
        exit 1
    fi
}

# 获取仓库信息
get_repo_info() {
    REPO_URL=$(git remote get-url origin)
    
    # 从 URL 提取用户名和仓库名
    if [[ $REPO_URL == git@github.com:* ]]; then
        # SSH 格式: git@github.com:user/repo.git
        REPO_PATH=${REPO_URL#git@github.com:}
        REPO_PATH=${REPO_PATH%.git}
    elif [[ $REPO_URL == https://github.com/* ]]; then
        # HTTPS 格式: https://github.com/user/repo.git
        REPO_PATH=${REPO_URL#https://github.com/}
        REPO_PATH=${REPO_PATH%.git}
    else
        REPO_PATH="unknown"
    fi
    
    USERNAME=$(echo $REPO_PATH | cut -d'/' -f1)
    REPONAME=$(echo $REPO_PATH | cut -d'/' -f2)
}

# 构建前端
build_frontend() {
    echo -e "${CYAN}📦 构建前端...${NC}"
    cd frontend
    
    # 安装依赖（如果需要）
    if [ ! -d "node_modules" ]; then
        echo -e "${DIM}   安装依赖...${NC}"
        npm install --silent
    fi
    
    # 构建
    npm run build
    
    cd ..
    echo -e "${GREEN}✓ 构建完成${NC}"
}

# 部署到 gh-pages
deploy_to_ghpages() {
    echo -e "${CYAN}🚀 部署到 GitHub Pages...${NC}"
    
    cd frontend
    
    # 使用 gh-pages 包部署
    if ! npm list gh-pages &>/dev/null; then
        echo -e "${DIM}   安装 gh-pages 工具...${NC}"
        npm install --save-dev gh-pages --silent
    fi
    
    # 部署
    npx gh-pages -d dist
    
    cd ..
    echo -e "${GREEN}✓ 部署完成${NC}"
}

# 主函数
main() {
    # 处理帮助
    if [ "$1" == "--help" ] || [ "$1" == "-h" ]; then
        show_help
        exit 0
    fi
    
    echo -e "\n${BOLD}${CYAN}╔════════════════════════════════════════════════╗${NC}"
    echo -e "${BOLD}${CYAN}║${NC}  ${BOLD}🚀 LLM Battlefield - 部署到 GitHub Pages${NC}   ${BOLD}${CYAN}║${NC}"
    echo -e "${BOLD}${CYAN}╚════════════════════════════════════════════════╝${NC}\n"
    
    # 检查环境
    echo -e "${BOLD}检查环境...${NC}"
    check_git
    echo -e "  ${GREEN}✓${NC} Git 仓库"
    
    check_node
    echo -e "  ${GREEN}✓${NC} Node.js"
    
    check_results
    echo -e "  ${GREEN}✓${NC} 结果文件"
    
    get_repo_info
    echo -e "  ${GREEN}✓${NC} 仓库: ${CYAN}${USERNAME}/${REPONAME}${NC}"
    
    echo ""
    
    # 构建
    build_frontend
    
    echo ""
    
    # 部署
    deploy_to_ghpages
    
    # 完成信息
    echo -e "\n${BOLD}${GREEN}✅ 部署成功!${NC}\n"
    echo -e "  ${BOLD}访问地址:${NC}"
    echo -e "  ${CYAN}https://${USERNAME}.github.io/${REPONAME}/${NC}"
    echo ""
    echo -e "  ${DIM}注意: 首次部署可能需要几分钟才能生效${NC}"
    echo -e "  ${DIM}如果页面显示 404，请检查 GitHub 仓库设置:${NC}"
    echo -e "  ${DIM}Settings → Pages → Source → 选择 'gh-pages' 分支${NC}"
    echo ""
}

main "$@"

