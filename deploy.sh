#!/bin/bash

# 代码提交系统部署脚本

# 检查Python是否已安装
if ! command -v python3 &> /dev/null; then
    echo "错误: Python 3 未安装"
    exit 1
fi

# 创建数据库（如果不存在）
if [ ! -f "code_submissions.db" ]; then
    echo "创建数据库..."
    python3 -c "from app import init_db; init_db()"
fi

# 创建systemd服务文件
echo "创建systemd服务文件..."
CURRENT_DIR=$(pwd)
cat > /tmp/codesubmission.service << EOF
[Unit]
Description=Code Submission System
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=$CURRENT_DIR
ExecStart=/usr/bin/python3 $CURRENT_DIR/app.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# 复制服务文件到systemd目录
sudo cp /tmp/codesubmission.service /etc/systemd/system/

# 重新加载systemd
sudo systemctl daemon-reload

# 启用服务
sudo systemctl enable codesubmission

# 启动服务
sudo systemctl start codesubmission

# 检查服务状态
sudo systemctl status codesubmission

echo "部署完成！"
echo "应用运行在端口 8000"
echo "默认管理员密码: code2023"
echo "请记得修改默认密码并定期备份数据库文件。"
