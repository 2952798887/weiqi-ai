#!/usr/bin/env python3
"""使用带反馈的预测记录更新模型。

使用方法：
1. 直接运行脚本：python feedback_and_train.py
   脚本会：
   - 加载预测历史记录
   - 只使用有反馈的记录进行训练
   - 训练完成后清空所有记录

示例：
python feedback_and_train.py
"""

import numpy as np
import pandas as pd
import json
import threading
from utils import load_model, save_model
from model import create_model
from training import train_model
from data_processing import preprocess_data

# 创建全局锁，用于保护prediction_history.json文件
FILE_LOCK = threading.Lock()

# 加载配置文件
with open('config.json', 'r') as f:
    CONFIG = json.load(f)

# 设置默认值
if "prediction" not in CONFIG:
    CONFIG["prediction"] = {}
CONFIG["prediction"].setdefault("prediction_history_path", "prediction_history.json")

# 简化配置访问
data_config = CONFIG["data"]
model_config = CONFIG["model"]
training_config = CONFIG["training"]
prediction_config = CONFIG["prediction"]


def load_prediction_history() -> list:
    """加载预测历史记录，增强了对大文件和异常情况的处理。
    
    Returns:
        预测历史记录列表。
    """
    with FILE_LOCK:  # 使用锁保护文件读取
        file_path = prediction_config["prediction_history_path"]
        try:
            # 首先读取文件内容，检查文件大小和格式
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # 检查文件是否为空或只有空格
            if not content.strip():
                print(f"警告：{file_path} 文件为空，返回空列表")
                return []
            
            # 检查文件内容长度，对于大文件进行提示
            content_length = len(content)
            if content_length > 1000000:  # 1MB
                print(f"提示：{file_path} 文件较大 ({content_length:,} 字符)，正在解析...")
            
            # 尝试解析JSON
            return json.loads(content)
        except FileNotFoundError:
            print(f"提示：{file_path} 文件不存在，返回空列表")
            return []
        except JSONDecodeError:
            print(f"预测历史记录文件格式错误，将清空文件: {prediction_config['prediction_history_path']}")
            # 清空文件，写入空列表
            with open(prediction_config["prediction_history_path"], "w", encoding="utf-8") as f:
                json.dump([], f, indent=2, default=str)
            return []
        except json.JSONDecodeError as e:
            print(f"错误：{file_path} JSON格式无效，尝试修复...")
            print(f"JSON解析错误：{e}")
            try:
                # 尝试修复：删除可能的尾随逗号或其他常见格式问题
                import re
                # 删除尾随逗号
                content = re.sub(r",\s*([}\]])", r" \1", content)
                # 删除可能的注释
                content = re.sub(r"//.*$", "", content, flags=re.MULTILINE)
                content = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
                # 再次尝试解析
                return json.loads(content)
            except Exception as repair_e:
                print(f"修复失败：{repair_e}")
                print("返回空列表")
                return []
        except Exception as e:
            print(f"加载 {file_path} 时发生未知错误：{e}")
            return []


def save_prediction_history(history: list) -> None:
    """保存预测历史记录。
    
    Args:
        history: 预测历史记录列表。
    """
    with FILE_LOCK:  # 使用锁保护文件写入
        with open(prediction_config["prediction_history_path"], "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, default=str)


def get_trained_model_config() -> dict:
    """获取训练模型的配置。
    
    Returns:
        模型配置字典。
    """
    return {
        "type": model_config["type"],
        "params": model_config["params"]
    }


def update_model_with_feedback() -> None:
    """使用带反馈的预测记录更新模型。"""
    # 加载预测历史
    history = load_prediction_history()
    
    print(f"总共找到 {len(history)} 条预测记录。")
    
    # 筛选数据：只保留有反馈的记录
    # 条件：
    # 1. prediction 不为空
    # 2. feedback 不为空
    feedback_records = [record for record in history if 
                       record.get("prediction") is not None and 
                       record.get("feedback") is not None]
    
    if not feedback_records:
        print("没有可用的带反馈的预测数据用于训练。")
        return
    
    print(f"使用 {len(feedback_records)} 条带反馈的记录进行训练。")
    
    # 准备训练数据
    # 首先检查所有记录的特征数量，找出最常见的特征数量
    if not feedback_records:
        print("没有可用的带反馈的预测数据用于训练。")
        return
    
    # 统计不同特征数量的记录数
    feature_counts = {}
    for record in feedback_records:
        n_feat = len(record["features"])
        feature_counts[n_feat] = feature_counts.get(n_feat, 0) + 1
    
    # 找出最常见的特征数量
    most_common_n_features = max(feature_counts, key=feature_counts.get)
    
    # 只使用具有最常见特征数量的记录进行训练
    filtered_records = [record for record in feedback_records if len(record["features"]) == most_common_n_features]
    
    print(f"发现不同特征数量的记录，使用最常见的 {most_common_n_features} 个特征进行训练。")
    print(f"筛选后使用 {len(filtered_records)} 条记录进行训练。")
    
    features_list = []
    labels_list = []
    
    for record in filtered_records:
        features = record["features"]
        prediction = record["prediction"]
        feedback = record["feedback"]
        
        # 从特征中提取当前玩家和棋盘大小信息
        current_player = features[0] if features else 0
        board_size = int((len(features) - 1) ** 0.5)  # 棋盘大小
        board_state = features[1:]  # 棋盘状态，不包括当前玩家
        
        # 获取所有有效位置（空位置）
        valid_positions = []
        for idx, value in enumerate(board_state):
            if value == -1:  # 空位置
                valid_positions.append(idx)
        
        # 根据反馈调整标签（适应任意范围的评分）
        if feedback >= 0:
            label = prediction
            # 调整正反馈权重，避免过度增强
            duplicate_count = max(1, min(5, feedback // 100))  # 每100分增加1次复制，最多5次
            for _ in range(duplicate_count - 1):
                features_list.append(features.copy())
                labels_list.append(label)
        else:
            # 对于负反馈，生成更合理的标签
            max_label = board_size * board_size
            
            # 优先从有效位置中选择新标签
            if valid_positions:
                # 尝试从有效位置中选择一个与原预测不同的位置
                attempts = 0
                while attempts < 10:
                    # 从有效位置中随机选择
                    label = np.random.choice(valid_positions)
                    if label != prediction:
                        break
                    attempts += 1
                else:
                    # 如果尝试10次都失败，选择第一个有效位置
                    label = valid_positions[0]
            else:
                # 如果没有有效位置，生成随机数
                attempts = 0
                while attempts < 10:
                    # 生成更合理的随机位置，避免边缘
                    x = np.random.randint(1, board_size - 1) if board_size > 2 else np.random.randint(0, board_size)
                    y = np.random.randint(1, board_size - 1) if board_size > 2 else np.random.randint(0, board_size)
                    label = y * board_size + x
                    if label != prediction:
                        break
                    attempts += 1
                else:
                    # 如果尝试10次都失败，生成随机数
                    label = np.random.randint(0, max_label)
                    if label == prediction:
                        label = (label + 1) % max_label
            
            # 增强负反馈权重，进一步增加负反馈样本的复制次数
            duplicate_count = 5  # 固定复制5次，增强负反馈学习
            for _ in range(duplicate_count - 1):
                features_list.append(features.copy())
                labels_list.append(label)
            
            # 添加位置惩罚：为负反馈的位置生成额外的惩罚样本
            # 对原预测位置生成多个惩罚样本，降低再次选择的概率
            penalty_count = 3  # 生成3个惩罚样本
            for _ in range(penalty_count):
                # 生成一个新的有效位置作为正确标签
                if valid_positions:
                    penalty_label = np.random.choice(valid_positions)
                    if penalty_label == prediction:
                        # 如果选择的位置与原预测相同，选择另一个
                        penalty_label = valid_positions[1] if len(valid_positions) > 1 else valid_positions[0]
                else:
                    # 如果没有有效位置，生成随机数
                    penalty_label = np.random.randint(0, max_label)
                    if penalty_label == prediction:
                        penalty_label = (penalty_label + 1) % max_label
                
                features_list.append(features.copy())
                labels_list.append(penalty_label)
                
            print(f"负反馈强化：样本复制 {duplicate_count} 次，位置惩罚：{penalty_count} 次")        
        features_list.append(features)
        labels_list.append(label)
    
    # 转换为DataFrame
    # 动态生成特征名称
    feature_names = [f"feature{i+1}" for i in range(most_common_n_features)]
    
    df = pd.DataFrame(features_list, columns=feature_names)
    df["target"] = labels_list
    
    # 优化：对于高维特征，进行更严格的特征选择
    if most_common_n_features > 30:
        print(f"检测到高维特征 ({most_common_n_features} 个)，正在进行严格特征选择...")
        
        # 使用相关系数进行特征选择
        corr_matrix = df.corr()
        target_corr = corr_matrix["target"].abs().sort_values(ascending=False)
        
        # 只保留前50个最相关的特征，增加特征数量
        top_features = target_corr.index[1:51]  # 排除目标变量本身
        df = df[list(top_features) + ["target"]]
        print(f"特征选择完成，保留了 {len(top_features)} 个最相关的特征")
    
    # 增加训练数据量检查
    if len(df) < 20:
        print("警告：训练数据量不足20条，模型可能难以收敛")
        print("建议：增加更多带反馈的预测记录后再训练模型")
    
    # 预处理数据
    processed_features, processed_labels = preprocess_data(df, data_config["preprocessing"])
    
    # 尝试加载现有模型进行微调，而不是创建新模型
    try:
        print("尝试加载现有模型进行微调...")
        existing_model = load_model(model_config["save_path"])
        new_model = existing_model
        print("成功加载现有模型，将进行微调")
    except Exception as e:
        print(f"无法加载现有模型：{e}，将创建新模型")
        # 创建新模型
        model_config_dict = get_trained_model_config()
        new_model = create_model(model_config_dict)
    
    # 训练模型
    train_data = (processed_features, processed_labels)
    
    # 使用更合理的验证集：从训练数据中划分一部分
    val_split = 0.2
    val_size = int(len(processed_features) * val_split)
    if val_size < 5:
        val_size = max(2, len(processed_features) // 5)  # 至少2个样本，最多20%样本
    
    val_indices = np.random.choice(len(processed_features), val_size, replace=False)
    train_indices = [i for i in range(len(processed_features)) if i not in val_indices]
    
    train_features = processed_features[train_indices]
    train_labels = processed_labels[train_indices]
    val_features = processed_features[val_indices]
    val_labels = processed_labels[val_indices]
    
    val_data = (val_features, val_labels)  # 使用真实的验证集
    
    print(f"开始训练模型...")
    print(f"训练集大小: {len(train_features)}, 验证集大小: {len(val_features)}")
    trained_model = train_model(new_model, (train_features, train_labels), val_data, training_config)
    print("模型训练完成！")
    
    # 保存更新后的模型
    save_model(trained_model, model_config["save_path"])
    print(f"模型已成功保存到：{model_config['save_path']}")
    print(f"模型已保存到 {model_config['save_path']}")
    
    # 不清空所有记录，只清空已用于训练的记录，保留最新的记录用于后续训练
    # 保留最新的100条记录
    remaining_records = [record for record in history if 
                        record.get("prediction") is None or 
                        record.get("feedback") is None]
    # 保留最近的50条有反馈记录用于累积学习
    recent_feedback_records = [record for record in history if 
                              record.get("prediction") is not None and 
                              record.get("feedback") is not None]
    remaining_records.extend(recent_feedback_records[-50:])
    
    save_prediction_history(remaining_records)
    print(f"已保留 {len(remaining_records)} 条记录用于后续训练。")

def main() -> None:
    """主函数。"""
    update_model_with_feedback()


if __name__ == "__main__":
    main()
