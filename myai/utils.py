#!/usr/bin/env python3
"""工具函数模块，提供通用的辅助功能。"""

import logging
import os
import pickle
from typing import Dict, Any, Union
import json
import time
import numpy as np


LoggerType = logging.Logger


def setup_logger(name: str, logging_config: Dict[str, Any]) -> LoggerType:
    """设置日志记录器。

    Args:
        name: 日志记录器名称。
        logging_config: 日志配置。

    Returns:
        配置好的日志记录器。
    """
    logger = logging.getLogger(name)
    
    # 设置日志级别
    level = logging_config.get('level', 'INFO').upper()
    logger.setLevel(getattr(logging, level))
    
    # 清除已有的处理器
    if logger.handlers:
        logger.handlers.clear()
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, level))
    
    # 创建格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)
    
    # 添加控制台处理器
    logger.addHandler(console_handler)
    
    # 如果配置了文件日志，添加文件处理器
    if logging_config.get('file'):
        file_path = logging_config['file']['path']
        file_level = logging_config['file'].get('level', 'INFO').upper()
        
        # 确保日志目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        file_handler = logging.FileHandler(file_path, encoding='utf-8')
        file_handler.setLevel(getattr(logging, file_level))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def save_model(model: Any, model_path: str) -> None:
    """保存模型到文件。

    Args:
        model: 要保存的模型实例。
        model_path: 模型保存路径。
    """
    # 确保目录存在
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    
    # 直接保存模型，覆盖已存在的文件
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    
    print(f"模型已成功保存到：{model_path}")


def load_model(model_path: str) -> Any:
    """从文件加载模型。

    Args:
        model_path: 模型文件路径。

    Returns:
        加载的模型实例。
    """
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    return model


def save_results(results: Dict[str, Any], results_path: str) -> None:
    """保存结果到文件。

    Args:
        results: 要保存的结果字典。
        results_path: 结果保存路径。
    """
    # 确保目录存在
    os.makedirs(os.path.dirname(results_path), exist_ok=True)
    
    # 处理numpy类型，转换为Python原生类型
    def convert_numpy_types(obj: Any) -> Any:
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.generic):
            return obj.item()
        elif isinstance(obj, dict):
            return {k: convert_numpy_types(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_numpy_types(item) for item in obj]
        return obj
    
    converted_results = convert_numpy_types(results)
    
    with open(results_path, 'w', encoding='utf-8') as f:
        json.dump(converted_results, f, indent=4, ensure_ascii=False)


def timer_decorator(func):
    """计时器装饰器，用于测量函数执行时间。

    Args:
        func: 要测量的函数。

    Returns:
        包装后的函数。
    """
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        print(f"{func.__name__} 执行时间: {execution_time:.4f} 秒")
        return result
    return wrapper


def create_directory(directory_path: str) -> None:
    """创建目录，如果目录已存在则忽略。

    Args:
        directory_path: 要创建的目录路径。
    """
    os.makedirs(directory_path, exist_ok=True)


def get_file_size(file_path: str) -> int:
    """获取文件大小（字节）。

    Args:
        file_path: 文件路径。

    Returns:
        文件大小（字节）。
    """
    return os.path.getsize(file_path)


def format_file_size(size_in_bytes: int) -> str:
    """格式化文件大小为人类可读的格式。

    Args:
        size_in_bytes: 文件大小（字节）。

    Returns:
        格式化后的文件大小字符串。
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_in_bytes < 1024:
            return f"{size_in_bytes:.2f} {unit}"
        size_in_bytes /= 1024
    return f"{size_in_bytes:.2f} PB"
