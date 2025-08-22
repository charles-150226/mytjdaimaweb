
# 代码提交系统

这是一个代码提交网页系统，允许用户提交代码并存储到服务器，管理员可以通过密码查看所有提交的代码。

## 功能特点

- 用户可以提交代码，包括作者、标题、描述、代码内容和编程语言
- 数据存储在SQLite数据库中
- 管理员可以通过密码登录查看所有提交的代码
- 响应式设计，适配不同设备
- 安全的密码哈希存储
- 支持反向代理部署

## 本地开发环境

### 1. 系统要求

- Python 3.6+
- 无需额外安装依赖（使用Python内置模块）

### 2. 运行应用

```bash
python app.py
```

应用将在 http://localhost:5000 上运行。

## 服务器部署

### 1. 上传文件

将项目所有文件上传到您的服务器。

### 2. 运行应用

```bash
python app.py
```

应用将在 http://yourserver.com:8000 上运行。

### 3. 使用Nginx反向代理（可选）

配置Nginx作为反向代理，示例配置：

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 4. 使用systemd管理服务（可选）

创建服务文件 `/etc/systemd/system/codesubmission.service`：

```ini
[Unit]
Description=Code Submission System
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/your/project
ExecStart=/usr/bin/python3 /path/to/your/project/app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

启用并启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable codesubmission
sudo systemctl start codesubmission
```

## 使用说明

### 提交代码

1. 访问主页
2. 在"提交代码"标签页中填写相关信息
3. 点击"提交代码"按钮

### 管理员查看

1. 访问主页
2. 切换到"管理员查看"标签页
3. 输入管理员密码（默认：admin123）
4. 点击"登录"按钮查看所有提交的代码

## 注意事项

- 默认管理员密码为"code2023"，请在实际使用前修改app.py中的ADMIN_PASSWORD_HASH变量
- 当前使用SQLite数据库存储数据，对于生产环境建议使用更强大的数据库系统
- 确保在生产环境中设置强密码和适当的安全措施
- 定期备份数据库文件
- 应用默认运行在8000端口，如有需要可在app.py中修改PORT变量
