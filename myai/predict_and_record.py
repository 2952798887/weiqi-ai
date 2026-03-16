#!/usr/bin/env python3
"""提供数据进行预测并记录结果，用于后续训练。

使用方法：
1. 直接运行脚本：python predict_and_record.py
2. 输入三个特征值，用逗号分隔（例如：1.2,3.4,5.6）
3. 脚本会输出预测结果和唯一的记录ID
4. 使用该ID通过feedback_and_train.py提供反馈

示例：
python predict_and_record.py
请输入三个特征值，用逗号分隔（例如：1.2,3.4,5.6），按q退出：1.2,3.4,5.6
输入特征：[1.2, 3.4, 5.6]
预测结果：0
预测已记录，ID：pred_20240101_120000_1234
请使用 feedback_and_train.py 更新模型：
python feedback_and_train.py --update_model
"""

import numpy as np
import pandas as pd
import json
from datetime import datetime
from utils import load_model, save_model
from data_processing import preprocess_data

# 配置
CONFIG = {
    "model_path": "models/decision_tree_model.pkl",
    "prediction_history_path": "prediction_history.json",
    "data_config": {
        "preprocessing": {
            "target_column": "target",
            "handle_missing": "fill",
            "fill_value": 0,
            "scaling": {
                "type": "standard"
            }
        }
    }
}


def load_prediction_history() -> list:
    """加载预测历史记录。
    
    Returns:
        预测历史记录列表。
    """
    try:
        with open(CONFIG["prediction_history_path"], "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_prediction_history(history: list) -> None:
    """保存预测历史记录。
    
    Args:
        history: 预测历史记录列表。
    """
    with open(CONFIG["prediction_history_path"], "w") as f:
        json.dump(history, f, indent=2, default=str)


def record_prediction(features: list, prediction: int, feedback: int) -> str:
    """记录预测结果和反馈评分。
    
    Args:
        features: 输入特征列表。
        prediction: 预测结果。
        feedback: 用户反馈评分（0-5）。
    
    Returns:
        预测记录ID。
    """
    # 生成唯一ID
    record_id = f"pred_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{np.random.randint(1000, 9999)}"
    
    # 创建记录 - 包含feedback字段，移除is_used_for_training字段
    record = {
        "id": record_id,
        "timestamp": datetime.now().isoformat(),
        "features": features,
        "prediction": prediction,
        "feedback": feedback
    }
    
    # 加载并更新历史记录
    history = load_prediction_history()
    history.append(record)
    save_prediction_history(history)
    
    return record_id


def main() -> None:
    """主函数。"""
    # 加载模型
    print("正在加载模型...")
    model = load_model(CONFIG["model_path"])
    print("模型加载成功！")
    
    while True:
        # 获取用户输入
        input_str = input("\n请输入特征值，用逗号分隔（例如：1.2,3.4,5.6），按q退出：")
        if input_str.lower() == "q":
            break
        
        try:
            # 解析输入
            features = list(map(float, input_str.split(",")))
            if len(features) < 1:
                print("错误：请至少输入一个特征值")
                continue
            
            print(f"输入特征：{features}")
            
            # 预处理特征
            # 创建临时DataFrame用于预处理，动态生成列名
            n_features = len(features)
            feature_names = [f"feature{i+1}" for i in range(n_features)]
            temp_df = pd.DataFrame([features + [0]], columns=feature_names + ["target"])
            processed_features, _ = preprocess_data(temp_df, CONFIG["data_config"]["preprocessing"])
            
            # 进行预测
            prediction = model.predict(processed_features)[0]
            print(f"预测结果：{prediction}")
            
            # 获取用户反馈评分（不限范围）
            while True:
                feedback_input = input("请输入反馈评分（整数，任意范围）：")
                try:
                    feedback = int(feedback_input)
                    break
                except ValueError:
                    print("错误：请输入有效的整数")
            
            # 记录预测和反馈
            record_id = record_prediction(features, int(prediction), feedback)
            print(f"预测和反馈已记录，ID：{record_id}")
            print("请使用 feedback_and_train.py 更新模型：")
            print(f"python feedback_and_train.py")
            
        except ValueError as e:
            print(f"错误：{e}")
        except Exception as e:
            print(f"发生未知错误：{e}")


if __name__ == "__main__":
    main()