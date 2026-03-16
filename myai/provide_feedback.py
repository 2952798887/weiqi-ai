#!/usr/bin/env python3
"""通过记录ID提供评分，更新prediction_history.json中的feedback字段。

使用方法：
1. 直接运行脚本并提供记录ID和评分：python provide_feedback.py --record_id <ID> --feedback <评分>
2. 脚本会更新指定ID的记录，添加或修改feedback字段
3. 支持任意整数评分

示例：
python provide_feedback.py --record_id pred_20260118_190000_1234 --feedback 5
评分已添加到记录：pred_20260118_190000_1234
"""

import json
import argparse
from json.decoder import JSONDecodeError

# 加载配置文件
with open('config.json', 'r') as f:
    CONFIG = json.load(f)

# 设置默认值
if "prediction" not in CONFIG:
    CONFIG["prediction"] = {}
CONFIG["prediction"].setdefault("prediction_history_path", "prediction_history.json")

# 简化配置访问
prediction_config = CONFIG["prediction"]


import threading

# 创建全局锁，用于保护prediction_history.json文件
FILE_LOCK = threading.Lock()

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
            print(f"错误：未找到预测历史记录文件：{prediction_config['prediction_history_path']}")
            return []
        except JSONDecodeError:
            print(f"预测历史记录文件格式错误，将清空文件: {prediction_config['prediction_history_path']}")
            # 清空文件，写入空列表
            with open(prediction_config["prediction_history_path"], "w") as f:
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


def find_record_by_id(history: list, record_id: str) -> dict:
    """根据ID查找记录。
    
    Args:
        history: 预测历史记录列表。
        record_id: 要查找的记录ID。
    
    Returns:
        找到的记录字典，未找到则返回None。
    """
    for record in history:
        if record["id"] == record_id:
            return record
    return None


def main() -> None:
    """主函数。"""
    # 解析命令行参数
    parser = argparse.ArgumentParser(description="通过记录ID提供评分")
    parser.add_argument("--record_id", type=str, required=True, help="预测记录ID（例如：pred_20260118_190000_1234）")
    parser.add_argument("--feedback", type=int, required=True, help="反馈评分（整数，任意范围）")
    args = parser.parse_args()
    
    record_id = args.record_id
    feedback = args.feedback
    
    # 加载预测历史记录
    history = load_prediction_history()
    if not history:
        exit(1)
    
    # 查找记录
    record = find_record_by_id(history, record_id)
    if not record:
        print(f"错误：未找到ID为 {record_id} 的记录")
        exit(1)
    
    # 更新记录的feedback字段
    old_feedback = record["feedback"]
    record["feedback"] = feedback
    
    # 保存更新后的记录
    save_prediction_history(history)
    
    # 输出结果
    if old_feedback is None:
        print(f"评分已添加到记录：{record_id}")
        print(f"  原评分：无")
        print(f"  新评分：{feedback}")
    else:
        print(f"评分已更新到记录：{record_id}")
        print(f"  原评分：{old_feedback}")
        print(f"  新评分：{feedback}")
    
    print(f"\n使用以下命令更新模型：")
    print(f"python feedback_and_train.py")


if __name__ == "__main__":
    main()
