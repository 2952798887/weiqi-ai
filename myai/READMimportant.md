## 预测-反馈-模型更新工作流

### 完整工作流说明

1. **预测**：使用 `predict.py` 脚本进行预测，获取预测结果和唯一记录ID
2. **反馈**：使用 `provide_feedback.py` 脚本为预测结果提供评分
3. **模型更新**：使用 `feedback_and_train.py` 脚本基于反馈数据重新训练模型

### 配置管理

所有脚本均从 `config.json` 文件加载配置，确保配置的一致性和集中管理。主要配置项包括：

| 配置项 | 说明 | 位置 |
| --- | --- | --- |
| 模型路径 | 训练好的模型保存路径 | `model.save_path` |
| 预测历史记录路径 | 预测记录和反馈数据的保存路径 | `prediction.prediction_history_path` |
| 数据预处理配置 | 包括目标列、缺失值处理、特征缩放等 | `data.preprocessing` |
| 模型配置 | 模型类型和参数 | `model` |
| 训练配置 | 交叉验证折数和评分指标 | `training` |

### 详细使用方法

#### 1. predict.py - 预测脚本

**功能**：通过命令行参数输入特征值，返回预测结果和唯一记录ID

**命令行参数**：
- `--features`：**必填**，特征值，用逗号分隔（例如：1.2,3.4,5.6）
  - 支持任意数量的特征值
  - 特征值必须是有效的浮点数
  - 示例：`--features 1.2,3.4,5.6`

**配置来源**：
- 从 `config.json` 加载配置
- 主要配置项：
  - 模型路径：`model.save_path`
  - 数据预处理配置：`data.preprocessing`
  - 预测历史记录路径：`prediction.prediction_history_path`

**返回结果**：
- 预测结果：模型预测的类别或值
- 记录ID：格式为 `pred_YYYYMMDD_HHMMSS_RANDOM`，用于后续提供反馈

**使用示例**：
```bash
# 基本用法
python predict.py --features 1.2,3.4,5.6

# 示例输出
预测结果：4
记录ID：pred_20260118_190000_1234
预测已记录，可使用 provide_feedback.py 提供评分
```

#### 2. provide_feedback.py - 反馈脚本

**功能**：通过记录ID为预测结果提供评分，更新 `prediction_history.json` 中的反馈字段

**命令行参数**：
- `--record_id`：**必填**，预测记录ID（例如：pred_20260118_190000_1234）
  - 必须是 `predict.py` 脚本返回的有效记录ID
  - 示例：`--record_id pred_20260118_190000_1234`
- `--feedback`：**必填**，反馈评分（整数，任意范围）
  - 支持任意整数评分
  - 评分 >= 0：表示预测结果正确或部分正确
  - 评分 < 0：表示预测结果错误（具体处理逻辑可在 `feedback_and_train.py` 中调整）
  - 示例：`--feedback 5` 或 `--feedback -1`

**配置来源**：
- 从 `config.json` 加载配置
- 主要配置项：
  - 预测历史记录路径：`prediction.prediction_history_path`

**返回结果**：
- 成功信息：显示评分已添加或更新
- 原评分和新评分对比
- 模型更新提示

**使用示例**：
```bash
# 基本用法
python provide_feedback.py --record_id pred_20260118_190000_1234 --feedback 5

# 示例输出
评分已添加到记录：pred_20260118_190000_1234
  原评分：无
  新评分：5

使用以下命令更新模型：
python feedback_and_train.py
```

#### 3. feedback_and_train.py - 模型更新脚本

**功能**：基于 `prediction_history.json` 中的反馈数据重新训练模型

**命令行参数**：
- 无额外命令行参数

**配置来源**：
- 从 `config.json` 加载配置
- 主要配置项：
  - 模型路径：`model.save_path`
  - 数据预处理配置：`data.preprocessing`
  - 模型配置：`model`
  - 训练配置：`training`
  - 预测历史记录路径：`prediction.prediction_history_path`

**处理流程**：
1. 加载 `prediction_history.json` 中的预测记录
2. 筛选出有反馈的记录
3. 统计不同特征数量的记录，使用最常见的特征数量进行训练
4. 根据反馈调整标签（评分 >= 0 时标签与预测一致，评分 < 0 时标签保持不变）
5. 使用筛选后的记录重新训练模型
6. 保存新模型到 `model.save_path`
7. 清空所有预测记录

**返回结果**：
- 记录统计信息：显示找到的记录数和用于训练的记录数
- 训练过程信息：显示模型训练进度
- 模型保存信息：显示模型保存路径
- 记录清空信息：显示所有记录已清空

**使用示例**：
```bash
# 基本用法
python feedback_and_train.py

# 示例输出
总共找到 5 条预测记录。
使用 3 条带反馈的记录进行训练。
发现不同特征数量的记录，使用最常见的 3 个特征进行训练。
筛选后使用 3 条记录进行训练。
开始训练模型...
模型训练完成！
模型已成功保存到：models/decision_tree_model.pkl
模型已保存到 models/decision_tree_model.pkl
所有预测记录已清空。
```

### 注意事项和最佳实践

1. **特征数量一致性**：
   - 建议在同一批预测中使用相同数量的特征
   - 模型会自动选择最常见的特征数量进行训练
   - 不同特征数量的记录会被过滤掉

2. **反馈评分策略**：
   - 评分 >= 0：表示预测结果正确或部分正确
   - 评分 < 0：表示预测结果错误
   - 建议使用一致的评分策略（例如：0-5分表示正确性，负值表示错误）

3. **模型更新频率**：
   - 建议积累一定数量的反馈记录后再更新模型（例如：10-20条）
   - 频繁更新模型可能导致模型过拟合
   - 可根据实际业务需求调整更新频率

4. **记录管理**：
   - 模型更新后所有记录会被清空
   - 如果需要保留历史记录，建议在更新模型前备份 `prediction_history.json`

5. **模型性能监控**：
   - 建议定期使用 `main.py --mode evaluate` 评估模型性能
   - 根据评估结果调整 `config.json` 中的模型参数

6. **配置一致性**：
   - 所有脚本共享同一套配置，修改 `config.json` 即可统一更新所有脚本的配置
   - 建议定期检查 `config.json` 确保配置的准确性

### 完整工作流示例

```bash
# 1. 进行预测
python predict.py --features 1.2,3.4,5.6
# 输出：预测结果：4，记录ID：pred_20260118_190000_1234

python predict.py --features 2.3,4.5,6.7
# 输出：预测结果：2，记录ID：pred_20260118_190100_5678

# 2. 提供反馈
python provide_feedback.py --record_id pred_20260118_190000_1234 --feedback 5
python provide_feedback.py --record_id pred_20260118_190100_5678 --feedback 4

# 3. 更新模型
python feedback_and_train.py

# 4. 使用更新后的模型进行新的预测
python predict.py --features 3.4,5.6,7.8
```

