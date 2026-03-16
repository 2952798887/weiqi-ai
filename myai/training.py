#!/usr/bin/env python3
"""训练模块，负责模型的训练过程。"""

from typing import Dict, Any, Tuple, Union
import numpy as np
from model import ModelType


TrainingHistoryType = Dict[str, list]


def train_model(model: ModelType, train_data: Tuple[np.ndarray, np.ndarray], 
                val_data: Tuple[np.ndarray, np.ndarray], 
                training_config: Dict[str, Any]) -> ModelType:
    """训练机器学习模型。

    Args:
        model: 要训练的模型实例。
        train_data: 训练数据，包含特征和标签。
        val_data: 验证数据，包含特征和标签。
        training_config: 训练配置。

    Returns:
        训练好的模型实例。
    """
    X_train, y_train = train_data
    X_val, y_val = val_data
    
    # 简单训练
    model.fit(X_train, y_train)
    
    return model


def validate_model(model: ModelType, val_data: Tuple[np.ndarray, np.ndarray],
                   scoring: str = 'accuracy') -> float:
    """使用验证集验证模型。

    Args:
        model: 训练好的模型实例。
        val_data: 验证数据，包含特征和标签。
        scoring: 评分指标。

    Returns:
        验证分数。
    """
    X_val, y_val = val_data
    y_pred = model.predict(X_val)
    
    # 根据评分指标计算分数
    if scoring == 'accuracy':
        return accuracy_score(y_val, y_pred)
    elif scoring == 'precision':
        return precision_score(y_val, y_pred)
    elif scoring == 'recall':
        return recall_score(y_val, y_pred)
    elif scoring == 'f1_score':
        return f1_score(y_val, y_pred)
    else:
        raise ValueError(f"不支持的评分指标: {scoring}")


def accuracy_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """计算准确率。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        
    Returns:
        准确率。
    """
    return np.mean(y_true == y_pred)


def precision_score(y_true: np.ndarray, y_pred: np.ndarray, average: str = 'macro') -> float:
    """计算精确率（支持多分类）。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        average: 平均策略，可选 'macro'（宏平均）、'micro'（微平均）或 'weighted'（加权平均）。
        
    Returns:
        精确率。
    """
    unique_classes = np.unique(np.concatenate((y_true, y_pred)))
    precision = 0.0
    
    if average == 'micro':
        # 微平均：将所有类别视为一个整体计算TP、FP、FN
        tp = np.sum(y_true == y_pred)
        fp = len(y_pred) - tp
        if tp + fp == 0:
            return 0.0
        return tp / (tp + fp)
    else:
        # 宏平均或加权平均
        class_precisions = []
        class_counts = []
        
        for cls in unique_classes:
            tp = np.sum((y_true == cls) & (y_pred == cls))
            fp = np.sum((y_true != cls) & (y_pred == cls))
            
            if tp + fp == 0:
                class_precisions.append(0.0)
            else:
                class_precisions.append(tp / (tp + fp))
            
            class_counts.append(np.sum(y_true == cls))
        
        if average == 'macro':
            # 宏平均：所有类别权重相等
            return np.mean(class_precisions)
        elif average == 'weighted':
            # 加权平均：按类别样本数量加权
            total = np.sum(class_counts)
            if total == 0:
                return 0.0
            weights = [count / total for count in class_counts]
            return np.sum([p * w for p, w in zip(class_precisions, weights)])
        else:
            raise ValueError(f"不支持的平均策略: {average}")


def recall_score(y_true: np.ndarray, y_pred: np.ndarray, average: str = 'macro') -> float:
    """计算召回率（支持多分类）。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        average: 平均策略，可选 'macro'（宏平均）、'micro'（微平均）或 'weighted'（加权平均）。
        
    Returns:
        召回率。
    """
    unique_classes = np.unique(np.concatenate((y_true, y_pred)))
    recall = 0.0
    
    if average == 'micro':
        # 微平均：将所有类别视为一个整体计算TP、FP、FN
        tp = np.sum(y_true == y_pred)
        fn = len(y_true) - tp
        if tp + fn == 0:
            return 0.0
        return tp / (tp + fn)
    else:
        # 宏平均或加权平均
        class_recalls = []
        class_counts = []
        
        for cls in unique_classes:
            tp = np.sum((y_true == cls) & (y_pred == cls))
            fn = np.sum((y_true == cls) & (y_pred != cls))
            
            if tp + fn == 0:
                class_recalls.append(0.0)
            else:
                class_recalls.append(tp / (tp + fn))
            
            class_counts.append(np.sum(y_true == cls))
        
        if average == 'macro':
            # 宏平均：所有类别权重相等
            return np.mean(class_recalls)
        elif average == 'weighted':
            # 加权平均：按类别样本数量加权
            total = np.sum(class_counts)
            if total == 0:
                return 0.0
            weights = [count / total for count in class_counts]
            return np.sum([r * w for r, w in zip(class_recalls, weights)])
        else:
            raise ValueError(f"不支持的平均策略: {average}")


def f1_score(y_true: np.ndarray, y_pred: np.ndarray, average: str = 'macro') -> float:
    """计算F1分数（支持多分类）。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        average: 平均策略，可选 'macro'（宏平均）、'micro'（微平均）或 'weighted'（加权平均）。
        
    Returns:
        F1分数。
    """
    precision = precision_score(y_true, y_pred, average=average)
    recall = recall_score(y_true, y_pred, average=average)
    
    if precision + recall == 0:
        return 0.0
    
    return 2 * (precision * recall) / (precision + recall)
