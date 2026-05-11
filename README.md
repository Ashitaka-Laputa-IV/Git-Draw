# Git-Draw

Git 提交信息统计工具，用于分析仓库的提交历史、参与者信息和时间分布。

## 功能特性

- 统计仓库提交总数
- 识别参与者及其提交量
- 计算每个参与者的提交占比
- 支持按时间粒度（天/周/月）统计提交分布
- 支持指定分支和时间范围
- 支持按邮箱或贡献者分组统计
- 输出 JSON 格式数据

## 使用方法

### 命令行方式

```bash
# 基本使用
python git_draw.py

# 指定仓库路径
python git_draw.py --repo /path/to/repo

# 指定分支
python git_draw.py --branch main

# 指定时间范围
python git_draw.py --since 2024-01-01 --until 2024-12-31

# 指定时间粒度
python git_draw.py --granularity week  # day/week/month

# 按邮箱分组（不合并同名贡献者）
python git_draw.py --by-email
```

### 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--repo` | Git 仓库路径 | 当前目录 |
| `--branch` | 指定分支 | 所有分支 |
| `--since` | 开始日期 (YYYY-MM-DD) | 仓库创建时间 |
| `--until` | 结束日期 (YYYY-MM-DD) | 当前时间 |
| `--granularity` | 时间粒度 (day/week/month) | day |
| `--by-contributor` | 按贡献者分组（合并同名） | 默认启用 |
| `--by-email` | 按邮箱分组（不合并） | 默认关闭 |

### Python 模块方式

```python
from git_draw import analyze_commits

result = analyze_commits(
    repo_path='.',
    branch='main',
    since='2024-01-01',
    until='2024-12-31',
    granularity='week',
    by_contributor=True
)

print(result)
```

## 输出示例

```json
{
  "total_commits": 100,
  "participants_count": 5,
  "time_range": {
    "since": "2024-01-01",
    "until": "2024-12-31"
  },
  "granularity": "month",
  "branch": "main",
  "contributors": [
    {
      "name": "John",
      "emails": ["john@example.com"],
      "commit_count": 45,
      "percentage": 45.0
    },
    {
      "name": "Jane",
      "emails": ["jane@example.com"],
      "commit_count": 30,
      "percentage": 30.0
    }
  ],
  "time_distribution": [
    {"period": "2024-01", "count": 10},
    {"period": "2024-02", "count": 15}
  ]
}
```

## 安装

无需额外依赖，Python 3.7+ 即可运行。