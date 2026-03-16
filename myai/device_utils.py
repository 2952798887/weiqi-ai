#!/usr/bin/env python3
"""设备工具模块，负责处理CPU/GPU选择和管理。"""

import numpy as np
from typing import Any, Tuple, Union

# 尝试导入CuPy，如果不可用则使用NumPy
use_cupy = False
try:
    import cupy as cp
    use_cupy = True
except ImportError:
    cp = None
    use_cupy = False

device = None


def set_device(device_type: str, gpu_id: int = 0) -> None:
    """设置计算设备。

    Args:
        device_type: 设备类型，可选值为 'cpu' 或 'gpu'。
        gpu_id: GPU设备ID，默认为0。
    """
    global device
    
    if device_type == 'gpu' and use_cupy:
        device = 'gpu'
        cp.cuda.Device(gpu_id).use()
    else:
        device = 'cpu'


def get_device() -> str:
    """获取当前使用的设备类型。

    Returns:
        当前使用的设备类型，'cpu' 或 'gpu'。
    """
    return device


def is_gpu_available() -> bool:
    """检查GPU是否可用。

    Returns:
        如果GPU可用返回True，否则返回False。
    """
    return use_cupy


def to_device(array: Union[np.ndarray, Any]) -> Union[np.ndarray, Any]:
    """将数组转换到当前设备。

    Args:
        array: 输入数组。

    Returns:
        转换后的数组，在GPU上为cupy数组，在CPU上为numpy数组。
    """
    if device == 'gpu' and use_cupy and isinstance(array, np.ndarray):
        return cp.asarray(array)
    return array


def to_cpu(array: Union[np.ndarray, Any]) -> np.ndarray:
    """将数组转换到CPU。

    Args:
        array: 输入数组，可以是numpy数组或cupy数组。

    Returns:
        numpy数组。
    """
    if device == 'gpu' and use_cupy and isinstance(array, cp.ndarray):
        return cp.asnumpy(array)
    return array


def get_array_module(array: Union[np.ndarray, Any]) -> Any:
    """获取数组对应的数组模块（numpy或cupy）。

    Args:
        array: 输入数组。

    Returns:
        numpy或cupy模块。
    """
    if device == 'gpu' and use_cupy and isinstance(array, cp.ndarray):
        return cp
    return np


def create_array_module(device_type: str) -> Any:
    """根据设备类型创建数组模块。

    Args:
        device_type: 设备类型，'cpu' 或 'gpu'。

    Returns:
        numpy或cupy模块。
    """
    if device_type == 'gpu' and use_cupy:
        return cp
    return np


def get_random_state(seed: int = None) -> Any:
    """获取随机状态。

    Args:
        seed: 随机种子。

    Returns:
        numpy或cupy的随机状态。
    """
    if device == 'gpu' and use_cupy:
        if seed is not None:
            cp.random.seed(seed)
        return cp.random
    else:
        if seed is not None:
            np.random.seed(seed)
        return np.random
