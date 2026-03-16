# 围棋游戏项目

一个基于Python和Tkinter开发的围棋游戏，支持多玩家、AI对战、多种游戏模式和外部AI集成。

## 目录结构

```
📁 treaweiqi/
├── game_config.py              # 游戏配置界面
├── go_game.py                  # 核心游戏逻辑
├── ai_player.py                # AI玩家实现
├── board_analyzer.py           # 棋盘分析模块
├── game_interface.py           # 游戏接口（阻塞版本）
├── game_interface_non_blocking.py  # 游戏接口（非阻塞版本）
├── external_ai_caller.py       # 外部AI调用器
├── test_myai_integration.py    # myai模块集成测试
└── myai/                       # 机器学习AI模块
    ├── main.py                 # 主入口文件
    ├── data_processing.py      # 数据处理模块
    ├── model.py                # 模型定义模块
    ├── training.py             # 训练模块
    ├── evaluation.py           # 评估模块
    ├── utils.py                # 工具函数模块
    ├── device_utils.py         # 设备管理模块
    ├── predict.py              # 预测脚本
    ├── provide_feedback.py     # 反馈脚本
    ├── feedback_and_train.py   # 反馈系统
    ├── config.json             # 配置文件
    └── models/                 # 模型保存目录
```

## 文件功能说明

### 1. game_config.py
**游戏配置界面**
- 提供图形化配置界面，用于设置游戏参数
- 支持选择玩家数量（2-4名）
- 支持设置棋盘大小（5-25）
- 提供四种游戏模式：空的、默认星位、一夫当关、随机生成
- 支持设置障碍物个数（10-100）
- 新增AI玩家选择复选框（AI1、AI2、AI3、AI4）
- 配置完成后启动游戏主程序

### 2. go_game.py
**核心游戏逻辑**
- 实现围棋游戏的主要功能
- 棋盘绘制和棋子放置
- 玩家轮流落子逻辑
- AI玩家支持
- 游戏状态管理
- 提供多种AI策略按钮（完全随机、优先杀敌、优先自保、综合）
- 势力范围计算和显示
- 计分功能

### 3. ai_player.py
**AI玩家实现**
- 实现多种AI策略：
  - `make_move1`: 完全随机落子
  - `make_move2`: 优先杀敌策略
  - `make_move3`: 优先自保策略
  - `make_move4`: 综合策略
- 基于棋盘分析结果进行决策
- 支持不同玩家数量和棋盘大小

### 4. board_analyzer.py
**棋盘分析模块**
- 提供棋盘状态分析功能
- 计算棋子影响力
- 支持多种游戏规则
- 为AI玩家提供决策依据

### 5. game_interface.py
**游戏接口（阻塞版本）**
- 提供简单的API接口，用于外部程序调用游戏功能
- 管理全局游戏实例
- 提供`init_game`函数初始化游戏
- 提供`move_stone`函数放置棋子
- 阻塞设计，游戏主循环会占用主线程

### 6. game_interface_non_blocking.py
**游戏接口（非阻塞版本，推荐）**
- 非阻塞设计，游戏主循环在后台线程运行
- 支持外部程序随时调用游戏功能
- 提供`init_game`函数初始化游戏
- 提供`move_stone`函数放置棋子
- 提供`get_game_instance`函数获取游戏实例
- 提供`destroy_game`函数清理资源
- 线程安全设计，支持多线程调用

### 7. external_ai_caller.py
**外部AI调用器**
- 用于集成外部AI服务
- 支持两种AI服务类型：
  - HTTP API：通过网络调用远程AI服务
  - 命令行工具：调用本地AI程序
- 自动AI循环，持续监控游戏状态
- 只在AI玩家回合执行落子
- 包含完整的错误处理和fallback机制
- 支持配置AI思考间隔时间

## 安装和运行

### 1. 安装依赖

```bash
# 安装所需库
pip install requests
```

### 2. 运行游戏

#### 方式1：通过配置界面启动（推荐）

```bash
python game_config.py
```

#### 方式2：直接启动游戏

```bash
python go_game.py
```

#### 方式3：通过外部接口启动

```bash
python game_interface_non_blocking.py
```

## 使用示例

### 1. 基本游戏流程

1. 运行 `game_config.py` 打开配置界面
2. 选择玩家数量（2-4）
3. 设置棋盘大小（5-25）
4. 选择游戏模式
5. 设置障碍物个数
6. 勾选需要AI控制的玩家（AI1-AI4）
7. 点击"开始游戏"按钮
8. 在棋盘上点击放置棋子
9. 使用右侧按钮测试AI策略

### 2. 外部程序调用示例

```python
from game_interface_non_blocking import init_game, move_stone
import time

# 初始化游戏
init_game(playernum=2, size=19, ai_players=[0])

# 等待游戏初始化
time.sleep(1)

# 放置棋子
move_stone(9, 9)  # 中心位置
move_stone(8, 9)  # 左邻
move_stone(9, 8)  # 上邻
```

### 3. 外部AI集成示例

```python
from external_ai_caller import ExternalAICaller

# 创建外部AI调用器
ai_caller = ExternalAICaller(
    ai_type='http',
    ai_url='http://localhost:5000/api/ai_move'
)

# 启动AI循环，每1秒思考一次
ai_caller.run_ai_loop(ai_interval=1)
```

## 外部AI集成

### 1. HTTP API 格式

**请求**：
```json
POST /api/ai_move
Content-Type: application/json

{
    "board_state": [[-1, -1, ...], [-1, -1, ...], ...],
    "current_player": "black",
    "board_size": 19
}
```

**响应**：
```json
{
    "x": 9,
    "y": 9
}
```

### 2. 命令行工具格式

**调用**：
```bash
./ai_tool --board "[[...]]" --player "black" --size 19
```

**输出**：
```json
{"x": 9, "y": 9}
```

## 游戏规则

- 支持2-4名玩家
- 玩家轮流落子
- 棋子放置后不能移动
- 支持障碍物
- 提供多种AI策略
- 支持势力范围计算和显示

## 棋盘状态表示

在代码中，棋盘状态使用数值表示，便于AI处理和分析：

| 数值 | 含义 |
|------|------|
| -2   | 障碍物 |
| -1   | 空位置 |
| 0    | 黑色玩家的棋子 |
| 1    | 白色玩家的棋子 |
| 2    | 红色玩家的棋子 |
| 3    | 蓝色玩家的棋子 |

### 玩家颜色对应关系

| 玩家索引 | 颜色 |
|----------|------|
| 0        | 黑色 |
| 1        | 白色 |
| 2        | 红色 |
| 3        | 蓝色 |

### 应用场景

- `boardnum` 数组：用于存储棋盘的数值化状态，便于AI分析
- `board` 数组：用于存储棋盘的实际状态，包含颜色信息
- 外部AI调用：通过数值化的棋盘状态与外部AI进行交互
- 棋盘分析：基于数值化状态计算棋子影响力和势力范围

## 技术特点

- 基于Python和Tkinter开发，跨平台兼容
- 模块化设计，易于扩展
- 支持外部AI集成
- 提供灵活的API接口
- 包含完整的错误处理
- 线程安全设计

## 开发说明

### 1. 添加新的AI策略

在 `ai_player.py` 中添加新的 `make_move` 方法，然后在 `go_game.py` 中添加对应的按钮和事件处理。

### 2. 修改游戏规则

在 `board_analyzer.py` 中修改棋盘分析逻辑，然后更新 `ai_player.py` 中的AI策略。

### 3. 扩展配置选项

在 `game_config.py` 中添加新的控件和参数处理逻辑。

## 许可证

本项目采用MIT许可证。

## 贡献

欢迎提交Issue和Pull Request！
