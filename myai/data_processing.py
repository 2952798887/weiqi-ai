#!/usr/bin/env python3
"""数据处理模块，负责数据的加载、预处理和划分。"""

import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any, Union
from device_utils import get_array_module, to_device, to_cpu


DatasetType = Tuple[np.ndarray, np.ndarray]
ProcessedDataType = Tuple[np.ndarray, np.ndarray]
SplitDataType = Tuple[DatasetType, DatasetType, DatasetType]


def load_data(data_path: str) -> pd.DataFrame:
    """加载数据集。

    Args:
        data_path: 数据集文件路径。

    Returns:
        加载后的 DataFrame。
    """
    # 根据文件扩展名选择加载方式
    if data_path.endswith('.csv'):
        data = pd.read_csv(data_path)
    elif data_path.endswith('.xlsx') or data_path.endswith('.xls'):
        data = pd.read_excel(data_path)
    elif data_path.endswith('.json'):
        data = pd.read_json(data_path)
    else:
        raise ValueError(f"不支持的文件格式: {data_path}")
    
    return data


def preprocess_data(data: pd.DataFrame, preprocessing_config: Dict[str, Any]) -> ProcessedDataType:
    """预处理数据。

    Args:
        data: 原始数据。
        preprocessing_config: 预处理配置。

    Returns:
        预处理后的特征和标签。
    """
    # 分离特征和标签
    features = data.drop(columns=[preprocessing_config['target_column']])
    labels = data[preprocessing_config['target_column']]
    
    # 处理缺失值
    if preprocessing_config.get('handle_missing', 'drop') == 'drop':
        features = features.dropna()
        labels = labels.loc[features.index]
    elif preprocessing_config.get('handle_missing') == 'fill':
        fill_value = preprocessing_config.get('fill_value', 0)
        features = features.fillna(fill_value)
    
    # 特征缩放 - 原生Python实现
    if preprocessing_config.get('scaling'):
        scaling_type = preprocessing_config['scaling'].get('type', 'standard')
        features_np = features.values
        
        if scaling_type == 'standard':
            # 标准缩放：(x - mean) / std
            mean = np.mean(features_np, axis=0)
            std = np.std(features_np, axis=0)
            # 避免除以0
            std[std == 0] = 1
            features = (features_np - mean) / std
        elif scaling_type == 'minmax':
            # 最小最大缩放：(x - min) / (max - min)
            min_val = np.min(features_np, axis=0)
            max_val = np.max(features_np, axis=0)
            # 避免除以0
            range_val = max_val - min_val
            range_val[range_val == 0] = 1
            features = (features_np - min_val) / range_val
    
    return features, labels.values


def split_data(data: ProcessedDataType, split_ratio: Dict[str, float]) -> SplitDataType:
    """划分数据集为训练集、验证集和测试集。

    Args:
        data: 预处理后的特征和标签。
        split_ratio: 划分比例配置，包含 train、val 和 test 键。

    Returns:
        训练集、验证集和测试集，每个集合包含特征和标签。
    """
    features, labels = data
    
    # 获取数组模块和随机状态
    xp = get_array_module(features)
    
    # 验证比例之和为1
    total_ratio = sum(split_ratio.values())
    if not np.isclose(total_ratio, 1.0):
        raise ValueError(f"划分比例之和必须为1，当前为: {total_ratio}")
    
    # 获取数据集大小
    n_samples = len(features)
    
    # 计算各集大小
    n_train = int(n_samples * split_ratio['train'])
    n_val = int(n_samples * split_ratio['val'])
    n_test = n_samples - n_train - n_val
    
    # 生成随机索引
    indices = xp.random.permutation(n_samples)
    
    # 划分索引
    train_indices = indices[:n_train]
    val_indices = indices[n_train:n_train+n_val]
    test_indices = indices[n_train+n_val:]
    
    # 划分数据集
    X_train, y_train = features[train_indices], labels[train_indices]
    X_val, y_val = features[val_indices], labels[val_indices]
    X_test, y_test = features[test_indices], labels[test_indices]
    
    return (X_train, y_train), (X_val, y_val), (X_test, y_test)


def encode_categorical(data: pd.DataFrame, categorical_columns: list) -> pd.DataFrame:
    """对分类特征进行独热编码。

    Args:
        data: 包含分类特征的数据。
        categorical_columns: 需要编码的分类特征列名列表。

    Returns:
        编码后的数据。
    """
    return pd.get_dummies(data, columns=categorical_columns)


def feature_selection(data: pd.DataFrame, target_column: str, k: int = 10) -> list:
    """选择与目标变量相关性最高的k个特征。

    Args:
        data: 数据集。
        target_column: 目标变量列名。
        k: 选择的特征数量。

    Returns:
        选择的特征列名列表。
    """
    corr_matrix = data.corr()
    target_corr = corr_matrix[target_column].abs().sort_values(ascending=False)
    selected_features = target_corr.index[1:k+1].tolist()  # 排除目标变量自身
    return selected_features
