# 围棋AI机器学习模块

这是一个为围棋游戏设计的机器学习AI模块，采用高内聚低耦合的设计，将不同功能拆分为独立的模块，便于维护和扩展。该应用程序支持GPU加速，具有交互式预测和模型更新功能，通过命令行参数进行预测和反馈管理。

该模块与围棋游戏无缝集成，为游戏提供智能AI决策支持。

## 项目结构

```
.
├── main.py                # 主入口文件，负责程序的初始化、配置加载和核心流程控制
├── data_processing.py     # 数据处理模块，负责数据的加载、预处理和划分
├── model.py               # 模型定义模块，负责创建各种机器学习模型
├── training.py            # 训练模块，负责模型的训练过程
├── evaluation.py          # 评估模块，负责模型的评估过程和指标计算
├── utils.py               # 工具函数模块，提供通用的辅助功能
├── device_utils.py        # 设备管理模块，负责GPU/CPU设备检测和管理
├── config.json            # 配置文件，包含程序运行所需的各种配置
├── data.csv               # 示例数据集，用于测试应用程序
├── predict.py             # 预测脚本，通过命令行参数输入特征进行预测
├── provide_feedback.py    # 反馈脚本，通过记录ID提供评分
├── feedback_and_train.py  # 反馈系统，基于用户反馈更新模型
├── requirements.txt       # 依赖文件，列出了所有需要的Python库
├── models/                # 模型保存目录
│   └── decision_tree_model.pkl  # 训练好的决策树模型
└── __pycache__/           # Python字节码缓存目录
```

## 文件功能说明

### 1. main.py
主入口文件，负责程序的初始化、配置加载和核心流程控制。

**主要功能**：
- 解析命令行参数
- 加载配置文件
- 设置计算设备（GPU/CPU）
- 设置日志记录
- 调用各个模块完成数据处理、模型创建、训练和评估
- 保存模型和结果

**使用方法**：
```bash
# 训练模式
python main.py --config config.json --mode train

# 评估模式
python main.py --config config.json --mode evaluate --model_path models/decision_tree_model.pkl
```

**命令行参数**：
- `--config`：配置文件路径，默认值为 `config.json`
- `--model_path`：预训练模型路径，用于评估或微调
- `--mode`：运行模式，可选值为 `train`（训练）或 `evaluate`（评估）

### 2. data_processing.py
数据处理模块，负责数据的加载、预处理和划分。

**主要功能**：
- 支持多种文件格式的数据加载（CSV、Excel、JSON）
- 数据预处理（缺失值处理、特征缩放）
- 数据集划分（训练集、验证集、测试集）
- 分类特征编码
- 特征选择

**主要函数**：
- `load_data(data_path)`：加载数据集
- `preprocess_data(data, preprocessing_config)`：预处理数据
- `split_data(data, split_ratio)`：划分数据集
- `encode_categorical(data, categorical_columns)`：对分类特征进行独热编码
- `feature_selection(data, target_column, k)`：选择与目标变量相关性最高的k个特征

### 3. model.py
模型定义模块，负责创建各种机器学习模型。

**主要功能**：
- 实现自定义决策树分类器
- 支持GPU加速（通过CuPy）和CPU回退
- 动态创建模型，根据配置选择合适的模型类型和参数

**主要函数**：
- `create_model(model_config)`：根据配置创建机器学习模型
- `get_model_params(model)`：获取模型的参数
- `set_model_params(model, params)`：设置模型的参数

### 4. device_utils.py
设备管理模块，负责GPU/CPU设备检测和管理。

**主要功能**：
- 检测GPU是否可用
- 设置计算设备（GPU/CPU）
- 提供统一的数据转换接口（CPU ↔ GPU）
- 获取当前设备类型

**主要函数**：
- `is_gpu_available()`：检测GPU是否可用
- `set_device(device_type, gpu_id)`：设置计算设备
- `get_device()`：获取当前设备类型
- `to_device(data)`：将数据转换到当前设备
- `to_cpu(data)`：将数据转换到CPU
- `get_array_module(data)`：获取当前设备的数组模块（numpy/cupy）

### 5. training.py
训练模块，负责模型的训练过程。

**主要功能**：
- 模型训练
- 模型验证
- 支持多种评分指标

**主要函数**：
- `train_model(model, train_data, val_data, training_config)`：训练机器学习模型
- `validate_model(model, val_data, scoring)`：使用验证集验证模型
- 各种评分指标计算函数（accuracy_score, precision_score, recall_score, f1_score）

### 6. evaluation.py
评估模块，负责模型的评估过程和指标计算。

**主要功能**：
- 自动检测任务类型（分类或回归）
- 计算分类评估指标（准确率、精确率、召回率、F1分数）
- 计算回归评估指标（MSE、RMSE、MAE、MAPE、R²）
- 支持GPU数据处理

**主要函数**：
- `evaluate_model(model, test_data, evaluation_config)`：评估机器学习模型
- `evaluate_classification_model(y_true, y_pred, evaluation_config)`：评估分类模型
- `evaluate_regression_model(y_true, y_pred, evaluation_config)`：评估回归模型
- 各种评估指标计算函数

### 7. utils.py
工具函数模块，提供通用的辅助功能。

**主要功能**：
- 日志设置
- 模型保存和加载
- 结果保存
- 计时器装饰器
- 目录创建
- 文件大小获取和格式化

**主要函数**：
- `setup_logger(name, logging_config)`：设置日志记录器
- `save_model(model, model_path)`：保存模型到文件
- `load_model(model_path)`：从文件加载模型
- `save_results(results, results_path)`：保存结果到文件
- `timer_decorator(func)`：计时器装饰器，用于测量函数执行时间
- `create_directory(directory_path)`：创建目录
- `get_file_size(file_path)`：获取文件大小
- `format_file_size(size_in_bytes)`：格式化文件大小为人类可读的格式

### 8. predict.py
预测脚本，通过命令行参数输入特征进行预测，并返回预测值和唯一ID。

**主要功能**：
- 加载预训练模型
- 通过命令行参数接收任意数量的特征值
- 生成预测结果
- 将预测记录保存到`prediction_history.json`（评分字段为空）
- 输出预测结果和唯一记录ID

**使用方法**：
```bash
python predict.py --features <特征值，用逗号分隔>
```

**示例**：
```bash
python predict.py --features 1.2,3.4,5.6
预测结果：0
记录ID：pred_20260118_190000_1234
```

### 9. provide_feedback.py
反馈脚本，通过记录ID提供评分，更新`prediction_history.json`中的feedback字段。

**主要功能**：
- 读取指定记录ID的预测记录
- 接收任意整数范围的评分
- 更新记录的feedback字段
- 保存更新后的记录

**使用方法**：
```bash
python provide_feedback.py --record_id <记录ID> --feedback <评分>
```

**示例**：
```bash
python provide_feedback.py --record_id pred_20260118_190000_1234 --feedback 5
评分已添加到记录：pred_20260118_190000_1234
  原评分：无
  新评分：5
```

### 10. feedback_and_train.py
反馈系统，基于用户反馈更新模型。

**主要功能**：
- 加载`prediction_history.json`中的预测记录
- 只使用有反馈的记录进行训练
- 适应任意数量的特征和任意整数评分
- 使用反馈数据重新训练模型
- 训练完成后清空所有预测记录

**使用方法**：
```bash
python feedback_and_train.py
```

**反馈评分说明**：
- 评分 >= 0：标签与预测一致
- 评分 < 0：标签保持不变（适用于多分类场景，实际应用中可根据业务调整）
- 支持任意整数范围的评分

## 配置文件说明

配置文件 `config.json` 包含了程序运行所需的各种配置，主要分为以下几个部分：

### 1. 计算设备配置
```json
"compute": {
    "device": "gpu",         // 计算设备："cpu" 或 "gpu"
    "gpu_id": 0              // GPU ID，仅当 device 为 "gpu" 时有效
}
```

### 2. 数据配置decision_tree_classifier
```json
"data": {
    "raw_data_path": "data.csv",        // 数据集文件路径，支持 CSV、Excel、JSON 格式
    "preprocessing": {
        "target_column": "target",      // 标签列名，即要预测的目标变量
        "handle_missing": "fill",       // 缺失值处理方式："drop"（删除包含缺失值的行）或 "fill"（填充缺失值）
        "fill_value": 0,                 // 缺失值填充值，仅当 handle_missing 为 "fill" 时有效
        "scaling": {                     // 特征缩放配置
            "type": "standard"          // 缩放类型："standard"（标准缩放，均值为0，方差为1）或 "minmax"（最小最大缩放，范围0-1）
        }
    },
    "split_ratio": {                     // 数据集划分比例，三部分之和必须为1
        "train": 0.7,                    // 训练集比例，用于模型训练
        "val": 0.15,                     // 验证集比例，用于模型选择和调参
        "test": 0.15                     // 测试集比例，用于模型最终评估
    }
}
```

### 3. 模型配置
```json
"model": {
    "type": "decision_tree_classifier", // 模型类型，目前支持决策树分类器
    "params": {
        "max_depth": 5,                  // 决策树的最大深度，限制模型复杂度，防止过拟合
        "min_samples_split": 2,          // 分裂节点所需的最小样本数
        "min_samples_leaf": 1,           // 叶节点所需的最小样本数
        "random_state": 42               // 随机种子，确保结果可复现
    },
    "save_path": "models/decision_tree_model.pkl" // 训练好的模型保存路径，仅在训练模式下有效
}
```

### 4. 训练配置
```json
"training": {
    "cv": 5,                             // 交叉验证折数，将训练集分成cv份进行交叉验证
    "scoring": "accuracy"               // 交叉验证评分指标，根据任务类型选择合适的指标
                                           // 分类任务：accuracy, precision, recall, f1, roc_auc等
                                           // 回归任务：r2, mse, rmse, mae, mape等
}
```

### 5. 评估配置
```json
"evaluation": {
    "metrics": ["accuracy", "precision", "recall", "f1_score"] // 评估指标列表，根据任务类型选择合适的指标
                                                                    // 分类任务：accuracy, precision, recall, f1_score, roc_auc等
                                                                    // 回归任务：mse, rmse, mae, mape, r2等
}
```

### 6. 日志配置
```json
"logging": {
    "level": "INFO",                    // 控制台日志级别：DEBUG, INFO, WARNING, ERROR, CRITICAL
                                           // DEBUG：最详细的日志，包含所有调试信息
                                           // INFO：普通信息日志，用于记录程序运行状态
                                           // WARNING：警告信息，用于记录潜在问题
                                           // ERROR：错误信息，用于记录错误事件
                                           // CRITICAL：严重错误信息，用于记录致命问题
    "file": {
        "path": "logs/ml_app.log",      // 日志文件保存路径
        "level": "DEBUG"                // 文件日志级别，可以比控制台日志更详细
    }
}
```

## 安装和使用

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 准备数据
将你的数据集放在项目目录下，或者修改配置文件中的 `raw_data_path` 路径。项目提供了两个示例数据集：
- `data.csv`：小型示例数据集
- `data_large.csv`：大型示例数据集

### 3. 配置参数
根据你的需求修改 `config.json` 配置文件，包括：
- 计算设备（GPU/CPU）
- 模型类型和参数
- 数据处理方式
- 训练和评估参数

### 4. 运行程序

#### 训练模式
```bash
python main.py --config config.json --mode train
```

#### 评估模式
```bash
python main.py --config config.json --mode evaluate --model_path models/decision_tree_model.pkl
```

#### 预测模式
```bash
python predict.py --features <特征值，用逗号分隔>
```

#### 反馈模式
```bash
python provide_feedback.py --record_id <记录ID> --feedback <评分>
```

#### 模型更新模式
```bash
python feedback_and_train.py
```

## 扩展和定制

### 添加新的模型类型
在 `model.py` 文件中添加新的模型类型和对应的创建逻辑。

### 添加新的评估指标
在 `evaluation.py` 文件中添加新的评估指标计算逻辑。

### 自定义数据处理流程
修改 `data_processing.py` 文件中的数据处理逻辑，添加新的数据处理步骤。

### 自定义日志格式
修改 `utils.py` 文件中的日志设置逻辑，调整日志格式和输出方式。


## 代码规范

- 遵循 PEP 8 编码规范
- 包含完整的文档字符串和类型注解
- 采用模块化设计，高内聚低耦合
- 代码结构清晰，便于维护和扩展
- 支持GPU加速和CPU回退

## 依赖库

- numpy>=1.24.0：数值计算库
- pandas>=2.0.0：数据处理库
- cupy-cuda11x>=12.0.0（可选）：GPU加速计算库

## 与围棋游戏集成

该模块与围棋游戏通过 `external_ai_caller.py` 进行集成，为游戏提供智能AI决策支持。

### 集成方式

1. **通过命令行工具调用**：围棋游戏可以通过命令行调用 `predict.py` 获取AI预测
2. **反馈机制**：游戏可以通过 `provide_feedback.py` 为AI提供反馈，帮助模型不断改进
3. **模型更新**：定期运行 `feedback_and_train.py` 更新模型，提高AI性能

### 集成示例

```python
# 围棋游戏中调用myai模块的示例
import subprocess
import json

# 调用预测脚本获取AI落子位置
result = subprocess.run(
    ['python', 'myai/predict.py', '--features', '0,0,0,1,0,0,0,0,0'],
    capture_output=True,
    text=True
)

# 解析预测结果
output = result.stdout.strip()
prediction = output.split('预测结果：')[1].split('\n')[0]
record_id = output.split('记录ID：')[1].strip()

# 落子后提供反馈
subprocess.run([
    'python', 'myai/provide_feedback.py',
    '--record_id', record_id,
    '--feedback', '5'  # 5表示预测正确
])
```

## 许可证

MIT License
