#!/usr/bin/env python3
"""通过命令行参数输入特征进行预测，并返回预测值和唯一ID。

使用方法：
1. 直接运行脚本并提供特征值：python predict.py --features 1.2,3.4,5.6
2. 脚本会输出预测结果和唯一的记录ID
3. 记录会保存到prediction_history.json，评分字段为空

示例：
python predict.py --features 1.2,3.4,5.6
预测结果：0
记录ID：pred_20260118_190000_1234
"""

import numpy as np
import pandas as pd
import json
import argparse
import threading
from datetime import datetime
from json.decoder import JSONDecodeError
from utils import load_model, save_model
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
prediction_config = CONFIG["prediction"]


def load_prediction_history() -> list:
    """加载预测历史记录。
    
    Returns:
        预测历史记录列表。
    """
    with FILE_LOCK:  # 使用锁保护文件读取
        try:
            with open(prediction_config["prediction_history_path"], "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return []
        except JSONDecodeError:
            print(f"预测历史记录文件格式错误，将清空文件: {prediction_config['prediction_history_path']}")
            # 清空文件，写入空列表
            with open(prediction_config["prediction_history_path"], "w", encoding="utf-8") as f:
                json.dump([], f, indent=2, default=str)
            return []


def save_prediction_history(history: list) -> None:
    """保存预测历史记录。
    
    Args:
        history: 预测历史记录列表。
    """
    with FILE_LOCK:  # 使用锁保护文件写入
        with open(prediction_config["prediction_history_path"], "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, default=str)


def record_prediction(features: list, prediction: int) -> str:
    """记录预测结果，评分字段设为null。
    
    Args:
        features: 输入特征列表。
        prediction: 预测结果。
    
    Returns:
        预测记录ID。
    """
    # 生成唯一ID
    record_id = f"pred_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{np.random.randint(1000, 9999)}"
    
    # 创建记录，评分字段设为null
    record = {
        "id": record_id,
        "timestamp": datetime.now().isoformat(),
        "features": features,
        "prediction": prediction,
        "feedback": None
    }
    
    # 加载并更新历史记录
    history = load_prediction_history()
    history.append(record)
    save_prediction_history(history)
    
    return record_id


def get_valid_positions(features):
    """从特征中获取所有有效的落子位置。
    
    Args:
        features: 输入特征列表，包含棋盘状态信息
        
    Returns:
        list: 有效的落子位置列表（标签形式）
    """
    # 提取棋盘状态
    current_player = int(features[0])
    board_state = features[1:]
    board_size = int(len(board_state) ** 0.5)  # 棋盘大小
    
    # 查找所有空位置（值为-1的位置）
    valid_positions = []
    for idx, value in enumerate(board_state):
        if value == -1:  # 空位置
            valid_positions.append(idx)
    
    return valid_positions

def main() -> None:
    """主函数。"""
    # 解析命令行参数
    parser = argparse.ArgumentParser(description="通过命令行参数输入特征进行预测")
    parser.add_argument("--features", type=str, required=True, help="特征值，用逗号分隔（例如：1.2,3.4,5.6）")
    parser.add_argument("--epsilon", type=float, default=0.2, help="探索概率，默认为0.2")
    args = parser.parse_args()
    
    # 解析特征值
    try:
        features = list(map(float, args.features.split(",")))
        if len(features) < 1:
            print("错误：请至少输入一个特征值")
            exit(1)
    except ValueError:
        print("错误：特征值必须是有效的浮点数，用逗号分隔")
        exit(1)
    
    # 获取有效的落子位置
    valid_positions = get_valid_positions(features)
    board_size = int((len(features) - 1) ** 0.5)  # 棋盘大小
    
    # 实现ε-贪婪策略
    epsilon = args.epsilon
    import random
    
    # 加载模型
    try:
        model = load_model(model_config["save_path"])
    except Exception as e:
        print(f"错误：无法加载模型：{e}")
        # 如果无法加载模型，随机选择一个有效位置
        if valid_positions:
            prediction = random.choice(valid_positions)
        else:
            # 如果没有有效位置，随机生成一个
            prediction = random.randint(0, board_size * board_size - 1)
    
    # 预处理特征
    try:
        # 动态生成特征名称
        n_features = len(features)
        feature_names = [f"feature{i+1}" for i in range(n_features)]
        temp_df = pd.DataFrame([features + [0]], columns=feature_names + ["target"])
        processed_features, _ = preprocess_data(temp_df, data_config["preprocessing"])
    except Exception as e:
        print(f"错误：预处理特征失败：{e}")
        # 如果预处理失败，随机选择一个有效位置
        if valid_positions:
            prediction = random.choice(valid_positions)
        else:
            # 如果没有有效位置，随机生成一个
            prediction = random.randint(0, board_size * board_size - 1)
    
    # 进行预测
    try:
        # 以ε概率随机选择，以(1-ε)概率使用模型预测
        if random.random() < epsilon or not valid_positions:
            # 随机选择一个位置
            if valid_positions:
                # 如果有有效位置，从有效位置中随机选择
                prediction = random.choice(valid_positions)
            else:
                # 如果没有有效位置，随机生成一个
                prediction = random.randint(0, board_size * board_size - 1)
        else:
            # 使用模型预测
            model_prediction = model.predict(processed_features)[0]
            
            # 添加随机性：如果模型预测的位置有效，有90%概率使用，10%概率选择其他有效位置
            if model_prediction in valid_positions and random.random() < 0.9:
                prediction = model_prediction
            else:
                # 从有效位置中随机选择一个
                if valid_positions:
                    prediction = random.choice(valid_positions)
                else:
                    # 如果没有有效位置，使用模型预测
                    prediction = model_prediction
    except Exception as e:
        print(f"错误：预测失败：{e}")
        # 如果预测失败，随机选择一个有效位置
        if valid_positions:
            prediction = random.choice(valid_positions)
        else:
            # 如果没有有效位置，随机生成一个
            prediction = random.randint(0, board_size * board_size - 1)
    
    # 记录预测
    try:
        record_id = record_prediction(features, int(prediction))
    except Exception as e:
        print(f"错误：记录预测失败：{e}")
        exit(1)
    
    # 输出结果
    print(f"预测结果：{prediction}")
    print(f"记录ID：{record_id}")
    print(f"预测已记录，可使用 provide_feedback.py 提供评分")


if __name__ == "__main__":
    main()
