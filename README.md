# stackproof · 栈码证明（稳网脚手架）

领域：底层逆向、硬件与形式化 · Coq 栈式虚拟机编译变换核验。

## 端口
- 前端工作台 http://localhost:8070
- 后端接口 http://localhost:13070

## 冒烟
```bash
docker compose up -d --build
curl http://localhost:13070/api/health
# 可选（本机已装 Coq 8.18）
make -C coq verify-smoke
make verify-smoke
```

## 说明
初始快照为可跑靶场：基础求值/编译/对拍可用；各变换阶段与主证明义务有意留作功能开发。
