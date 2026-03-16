#!/usr/bin/env python3
"""评估模块，负责模型的评估过程和指标计算。"""

from typing import Dict, Any, Tuple, Union
import numpy as np
from model import ModelType
from device_utils import get_array_module, to_cpu


EvaluationMetricsType = Dict[str, float]


def evaluate_model(model: ModelType, test_data: Tuple[np.ndarray, np.ndarray],
                   evaluation_config: Dict[str, Any]) -> EvaluationMetricsType:
    """评估机器学习模型。

    Args:
        model: 要评估的模型实例。
        test_data: 测试数据，包含特征和标签。
        evaluation_config: 评估配置。

    Returns:
        评估指标字典。
    """
    X_test, y_test = test_data
    y_pred = model.predict(X_test)
    
    # 确保所有数据都在CPU上
    y_test = to_cpu(y_test)
    y_pred = to_cpu(y_pred)
    
    # 检测任务类型（分类或回归）
    is_classification = hasattr(model, 'predict_proba') or hasattr(model, 'decision_function')
    
    if is_classification:
        metrics = evaluate_classification_model(y_test, y_pred, evaluation_config)
    else:
        metrics = evaluate_regression_model(y_test, y_pred, evaluation_config)
    
    return metrics


def evaluate_classification_model(y_true: np.ndarray, y_pred: np.ndarray,
                                  evaluation_config: Dict[str, Any]) -> EvaluationMetricsType:
    """评估分类模型。

    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        evaluation_config: 评估配置。

    Returns:
        分类评估指标字典。
    """
    metrics = {}
    
    # 基本分类指标
    metrics['accuracy'] = accuracy_score(y_true, y_pred)
    metrics['precision'] = precision_score(y_true, y_pred)
    metrics['recall'] = recall_score(y_true, y_pred)
    metrics['f1_score'] = f1_score(y_true, y_pred)
    
    return metrics


def evaluate_regression_model(y_true: np.ndarray, y_pred: np.ndarray,
                             evaluation_config: Dict[str, Any]) -> EvaluationMetricsType:
    """评估回归模型。

    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        evaluation_config: 评估配置。

    Returns:
        回归评估指标字典。
    """
    metrics = {}
    
    # 基本回归指标
    metrics['mse'] = mean_squared_error(y_true, y_pred)
    metrics['rmse'] = np.sqrt(metrics['mse'])
    metrics['mae'] = mean_absolute_error(y_true, y_pred)
    metrics['mape'] = mean_absolute_percentage_error(y_true, y_pred)
    metrics['r2'] = r2_score(y_true, y_pred)
    
    return metrics

# 分类指标函数
def accuracy_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """计算准确率。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        
    Returns:
        准确率。
    """
    return np.mean(y_true == y_pred)

def precision_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """计算精确率（二分类）。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        
    Returns:
        精确率。
    """
    # 二分类，假设正类为1，负类为0
    tp = np.sum((y_true == 1) & (y_pred == 1))
    fp = np.sum((y_true == 0) & (y_pred == 1))
    
    if tp + fp == 0:
        return 0.0
    
    return tp / (tp + fp)

def recall_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """计算召回率（二分类）。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        
    Returns:
        召回率。
    """
    # 二分类，假设正类为1，负类为0
    tp = np.sum((y_true == 1) & (y_pred == 1))
    fn = np.sum((y_true == 1) & (y_pred == 0))
    
    if tp + fn == 0:
        return 0.0
    
    return tp / (tp + fn)

def f1_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """计算F1分数（二分类）。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        
    Returns:
        F1分数。
    """
    precision = precision_score(y_true, y_pred)
    recall = recall_score(y_true, y_pred)
    
    if precision + recall == 0:
        return 0.0
    
    return 2 * (precision * recall) / (precision + recall)

# 回归指标函数
def mean_squared_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """计算均方误差。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        
    Returns:
        均方误差。
    """
    return np.mean((y_true - y_pred) ** 2)

def mean_absolute_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """计算平均绝对误差。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        
    Returns:
        平均绝对误差。
    """
    return np.mean(np.abs(y_true - y_pred))

def mean_absolute_percentage_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """计算平均绝对百分比误差。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        
    Returns:
        平均绝对百分比误差。
    """
    # 避免除以0
    y_true = np.where(y_true == 0, 1e-10, y_true)
    return np.mean(np.abs((y_true - y_pred) / y_true)) * 100

def r2_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """计算决定系数R²。
    
    Args:
        y_true: 真实标签。
        y_pred: 预测标签。
        
    Returns:
        决定系数R²。
    """
    ss_total = np.sum((y_true - np.mean(y_true)) ** 2)
    ss_residual = np.sum((y_true - y_pred) ** 2)
    
    if ss_total == 0:
        return 1.0 if ss_residual == 0 else 0.0
    
    return 1 - (ss_residual / ss_total)
