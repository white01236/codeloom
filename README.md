# CodeLoom · 编程学习平台（可运行骨架）

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/status-在研原型-orange)

> [在线入口：codeloom-learn.app.workbuddy.host ↗](https://codeloom-learn.app.workbuddy.host/?sharecode=H3UHFJ77XE) ｜ [GitHub 网站](https://white01236.github.io/codeloom/) ｜ ← [返回个人主页](https://white01236.github.io/-white01236.github.io/) ｜ 同系列项目：[CodeLoom](https://github.com/white01236/codeloom) · [GeoKB](https://github.com/white01236/geokb) · [GeoPipe](https://github.com/white01236/geotoolbox) · [DevTrack](https://github.com/white01236/devtrack)

面向 C++ / Python / Java 的交互式练习与判题平台最小可用版本（MVP）。零第三方依赖，Python 标准库即可启动，适配「先跑通单语言判题闭环」的实施路线。

## 快速启动

```bash
git clone https://github.com/white01236/codeloom.git
cd codeloom
python server.py
```

浏览器打开 **http://127.0.0.1:8000**。如需换端口：`PORT=8080 python server.py`。Windows 用户也可以直接双击 `run.bat` 启动。

## 已实现功能

- **分阶题库（58 题 · 10 类）**：语法基础 / 栈与队列 / 链表与堆 / 哈希与矩阵 / 树与图搜索 / 双指针与窗口 / 二分与排序 / 动态规划 / **面试高频** / 遥感实战；含爬楼梯、只出现一次的数字、大数加法、最长无重复子串、全排列、括号生成、LRU 缓存、接雨水、编辑距离、最长回文子串、最长公共子序列、分割等和子集、寻找峰值、快速幂、埃氏筛、朋友圈数量、单调队列、逆序对、BFS 最短路等大厂高频与经典题型，每题配 Python / Java / C++ 初始模板与标准解法，支持按类别筛选
- **在线判题**：Python 完整支持；检测到 `javac` + `java` 自动启用 Java；检测到 `g++` 或 `clang++` 自动启用 C++（未安装时界面会标注）；支持题目级 `float_tolerance` 浮点容差比对与逐行尾随空白归一化
- **逐用例反馈**：展示期望输出、实际输出、运行耗时、编译错误与运行错误
- **全量用例可见**：题目面板可展开查看全部测试用例的输入与期望输出（学习平台模式），每个用例带类型标签（最小边界 / 边界值 / 特殊值 / 等价类 / 极端值 / 压力用例），按一般程序测试标准设计并可用 `tools/gen_edge_cases.py` 幂等扩充
- **渐进提示与参考思路**：折叠查看，不直接暴露答案
- **参考题解**：每题附分步解题步骤与 Python 标准解法完整源码（`solutions/python/`，经判题器逐用例实测），默认折叠并提示先独立完成
- **背诵知识点手册**（`knowledge/`，面向校招备考）：按「先数据结构再算法，后进阶」分五篇组织——预备篇（复杂度分析）、数据结构篇（数组与字符串、链表、栈与队列、哈希表、堆与 TopK、树与图搜索）、算法篇（排序、二分、双指针与滑动窗口、位运算、回溯、动态规划）、进阶篇（并查集与图论进阶、数学与数论速查）、冲刺篇（大厂高频问答、学习路径与题解笔记）。每章附常用函数/API 速查表（附讲解与复杂度）与概念对照（如单链/双链/循环链表区别、三种树存储方式、DP 模型表），代码示例覆盖 Python + C++
- **错题本与进度**：未通过自动收录，通过自动移除；代码草稿、语言选择与通过状态保存在浏览器本地
- **提交统计与记录**：服务端 `data/submissions.json` 持久化，提供提交次数、通过率与按语言分布统计

## 目录结构

```
codeloom/
├── server.py              # HTTP 服务与 API 路由
├── app/
│   ├── judge.py           # 判题核心：编译/执行/超时/用例比对
│   ├── problems.py        # 题库读取与公开视图（隐藏测试用例）
│   └── storage.py         # 提交记录持久化
├── data/
│   ├── problems.json      # 题库（含测试用例、提示、参考思路、分步题解、初始模板）
│   └── submissions.json   # 运行后自动生成
├── static/                # 前端单页（HTML/CSS/JS，零依赖）
├── solutions/python/      # 每题 Python 标准解法（经判题器逐用例实测）
├── knowledge/             # 背诵知识点手册（14 专题，每个考点配 Python + C++ 示例代码）
├── tests/test_judge.py    # 判题单元测试
├── requirements.txt       # 依赖说明（仅标准库）
├── run.bat                # Windows 一键启动
└── LICENSE                # MIT
```

## API

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/health` | 服务状态与可用语言 |
| GET | `/api/problems` | 题目列表（不含测试用例）与已完成题目 |
| GET | `/api/problems/{id}` | 单题详情 |
| POST | `/api/submit` | 提交代码判题，body: `{problem_id, language, code}` |
| GET | `/api/submissions` | 最近 50 条提交记录（按时间倒序） |
| GET | `/api/stats` | 提交次数、通过率、按语言分布与分阶通过进度 |

## 测试

```bash
python -m unittest discover -s tests -v
```

## 添加新题

在 `data/problems.json` 追加一个对象，字段说明：

- `id`、`title`、`level`（`语法基础` / `数据结构` / `遥感实战`）、`difficulty`（`简单` / `中等` / `进阶`）、`tags`
- 可选 `float_tolerance`（如 `0.005`）：逐行浮点数比对时允许该误差，适合数值型题目
- `statement`、`input_format`、`output_format`、`sample_input`、`sample_output`
- `test_cases`：`[{"input": "...", "expected": "..."}]`，判题时统一按去首尾空白 + 统一换行比对
- `hint`、`approach`
- `starter`：`{"python": "...", "java": "...", "cpp": "..."}` 初始代码模板

## 安全说明与后续路线

当前 `judge.py` 使用 `subprocess` + 超时 + 临时目录做基础隔离，仅适用于**本地开发与课程演示**，不能抵御恶意代码。生产环境应：

1. 将执行环节迁移到 Docker / 容器沙箱，限制 CPU、内存、网络与文件系统
2. 后端切换到 FastAPI + PostgreSQL，增加用户系统与题目管理后台
3. 前端迁移到 React，接入提示式答疑助手与学习路径可视化

## 相关项目

个人主页：[white01236.github.io/-white01236.github.io](https://white01236.github.io/-white01236.github.io/)

同系列在研项目：

- [GeoKB · 个人知识库智能体（遥感 × CV）](https://github.com/white01236/geokb)
- [GeoPipe · 小型工具箱与工具编排智能体](https://github.com/white01236/geotoolbox)

