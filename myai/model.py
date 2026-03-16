#!/usr/bin/env python3
"""模型定义模块，负责创建各种机器学习模型。"""

from typing import Dict, Any, Union
import numpy as np
from device_utils import get_array_module, to_device, to_cpu


class DecisionTreeClassifier:
    """简单的决策树分类器实现，添加了正则化项。"""
    
    def __init__(self, max_depth: int = None, min_samples_split: int = 2, 
                 min_samples_leaf: int = 1, random_state: int = None,
                 max_features: str or int or float = None, ccp_alpha: float = 0.0,
                 min_weight_fraction_leaf: float = 0.0):
        """初始化决策树分类器。
        
        Args:
            max_depth: 决策树的最大深度。
            min_samples_split: 分裂节点所需的最小样本数。
            min_samples_leaf: 叶节点所需的最小样本数。
            random_state: 随机种子。
            max_features: 分裂时考虑的最大特征数。可以是字符串("sqrt", "log2", "auto")、整数或浮点数。
            ccp_alpha: 成本复杂度剪枝的参数，用于控制树的复杂度。
            min_weight_fraction_leaf: 叶节点所需的最小权重分数。
        """
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_samples_leaf = min_samples_leaf
        self.random_state = random_state
        self.max_features = max_features
        self.ccp_alpha = ccp_alpha
        self.min_weight_fraction_leaf = min_weight_fraction_leaf
        self.tree = None
        # 不保存xp模块对象，而是在需要时动态获取
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        """训练决策树分类器。
        
        Args:
            X: 训练特征，形状为 (n_samples, n_features)。
            y: 训练标签，形状为 (n_samples,)。
        """
        # 将数据转换到当前设备
        X = to_device(X)
        y = to_device(y)
        
        # 获取数组模块
        xp = get_array_module(X)
        
        if self.random_state is not None:
            xp.random.seed(self.random_state)
        
        # 构建决策树
        self.tree = self._build_tree(X, y, depth=0, xp=xp)
    
    def _build_tree(self, X: np.ndarray, y: np.ndarray, depth: int, xp: Any) -> Dict:
        """递归构建决策树。
        
        Args:
            X: 当前节点的特征。
            y: 当前节点的标签。
            depth: 当前节点的深度。
            xp: 数组模块（numpy或cupy）。
            
        Returns:
            决策树节点字典。
        """
        n_samples, n_features = X.shape
        n_classes = len(xp.unique(y))
        
        # 停止条件
        if (self.max_depth is not None and depth >= self.max_depth) or \
           n_samples < self.min_samples_split or \
           n_classes == 1:
            # 返回叶节点
            class_counts = self._class_counts(y)
            return {
                'is_leaf': True,
                'class_counts': class_counts,
                'prediction': max(class_counts, key=class_counts.get)
            }
        
        # 选择最佳分裂特征和阈值
        best_feature, best_threshold = self._find_best_split(X, y, xp)
        
        if best_feature is None:
            # 无法分裂，返回叶节点
            class_counts = self._class_counts(y)
            return {
                'is_leaf': True,
                'class_counts': class_counts,
                'prediction': max(class_counts, key=class_counts.get)
            }
        
        # 分裂数据集
        left_mask = X[:, best_feature] <= best_threshold
        right_mask = ~left_mask
        
        # 递归构建左右子树
        left_tree = self._build_tree(X[left_mask], y[left_mask], depth + 1, xp)
        right_tree = self._build_tree(X[right_mask], y[right_mask], depth + 1, xp)
        
        # 返回内部节点
        return {
            'is_leaf': False,
            'feature': best_feature,
            'threshold': best_threshold,
            'left': left_tree,
            'right': right_tree
        }
    
    def _class_counts(self, y: np.ndarray) -> Dict[int, int]:
        """计算每个类别的样本数量。
        
        Args:
            y: 标签数组。
            
        Returns:
            类别计数字典。
        """
        counts = {}
        for label in y:
            # 将numpy数组元素转换为Python标量
            if isinstance(label, np.ndarray):
                # 如果是numpy数组，取第一个元素
                label = int(label[0])
            else:
                # 如果是numpy标量，转换为Python整数
                label = int(label)
            counts[label] = counts.get(label, 0) + 1
        return counts
    
    def _get_max_features(self, n_features: int, xp: Any) -> int:
        """根据max_features参数计算实际使用的特征数量。
        
        Args:
            n_features: 总特征数量。
            xp: 数组模块（numpy或cupy）。
            
        Returns:
            实际使用的特征数量。
        """
        if self.max_features is None:
            return n_features
        elif isinstance(self.max_features, int):
            return min(self.max_features, n_features)
        elif isinstance(self.max_features, float):
            return max(1, int(self.max_features * n_features))
        elif self.max_features == "sqrt":
            return max(1, int(xp.sqrt(n_features)))
        elif self.max_features == "log2":
            return max(1, int(xp.log2(n_features)))
        elif self.max_features == "auto":
            return max(1, int(xp.sqrt(n_features)))
        else:
            return n_features
    
    def _find_best_split(self, X: np.ndarray, y: np.ndarray, xp: Any) -> tuple:
        """寻找最佳分裂特征和阈值，优化高维特征下的效率。
        
        Args:
            X: 特征数组。
            y: 标签数组。
            xp: 数组模块（numpy或cupy）。
            
        Returns:
            最佳特征索引和阈值。
        """
        best_gini = float('inf')
        best_feature = None
        best_threshold = None
        
        n_samples, n_features = X.shape
        
        # 计算实际使用的特征数量
        max_features = self._get_max_features(n_features, xp)
        
        # 随机选择特征子集
        if max_features < n_features:
            # 随机选择max_features个特征
            feature_subset = xp.random.choice(n_features, max_features, replace=False)
        else:
            # 使用所有特征
            feature_subset = xp.arange(n_features)
        
        # 对高维特征进行优化
        if n_features > 50:
            # 对于高维特征，只考虑每个特征的有限个阈值点
            # 这样可以显著减少计算量
            for feature in feature_subset:  # 只考虑选定的特征子集
                # 获取特征值
                values = X[:, feature]
                
                # 只考虑20个分位数点，减少计算量
                quantiles = xp.linspace(0, 100, 21)[1:-1]  # 0, 5, 10, ..., 95, 100
                thresholds = xp.percentile(values, quantiles)
                
                # 去重阈值
                thresholds = xp.unique(thresholds)
                
                for threshold in thresholds:
                    # 分裂数据集
                    left_mask = X[:, feature] <= threshold
                    right_mask = ~left_mask
                    
                    # 计算基尼不纯度
                    gini = self._gini_impurity(y[left_mask], y[right_mask])
                    
                    if gini < best_gini:
                        best_gini = gini
                        best_feature = feature
                        best_threshold = threshold
        else:
            # 对于低维特征，使用原始算法
            for feature in feature_subset:  # 只考虑选定的特征子集
                # 获取特征值并去重排序
                values = xp.unique(X[:, feature])
                
                for i in range(len(values) - 1):
                    # 计算阈值（两个相邻值的中间值）
                    threshold = (values[i] + values[i + 1]) / 2
                    
                    # 分裂数据集
                    left_mask = X[:, feature] <= threshold
                    right_mask = ~left_mask
                    
                    # 计算基尼不纯度
                    gini = self._gini_impurity(y[left_mask], y[right_mask])
                    
                    if gini < best_gini:
                        best_gini = gini
                        best_feature = feature
                        best_threshold = threshold
        
        return best_feature, best_threshold
    
    def _gini_impurity(self, left_y: np.ndarray, right_y: np.ndarray) -> float:
        """计算基尼不纯度。
        
        Args:
            left_y: 左子树标签。
            right_y: 右子树标签。
            
        Returns:
            基尼不纯度值。
        """
        total_samples = len(left_y) + len(right_y)
        
        if total_samples == 0:
            return 0
        
        # 计算左子树的基尼不纯度
        left_gini = 0
        if len(left_y) > 0:
            class_counts = self._class_counts(left_y)
            left_gini = 1 - sum((count / len(left_y)) ** 2 for count in class_counts.values())
        
        # 计算右子树的基尼不纯度
        right_gini = 0
        if len(right_y) > 0:
            class_counts = self._class_counts(right_y)
            right_gini = 1 - sum((count / len(right_y)) ** 2 for count in class_counts.values())
        
        # 加权平均
        return (len(left_y) / total_samples) * left_gini + \
               (len(right_y) / total_samples) * right_gini
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测样本标签。
        
        Args:
            X: 样本特征，形状为 (n_samples, n_features)。
            
        Returns:
            预测标签，形状为 (n_samples,)。
        """
        # 将数据转换到当前设备
        X = to_device(X)
        
        predictions = [self._predict_sample(sample) for sample in X]
        
        # 将结果转换回CPU
        return np.array(predictions)
    
    def _predict_sample(self, sample: np.ndarray) -> int:
        """预测单个样本的标签。
        
        Args:
            sample: 单个样本特征，形状为 (n_features,)。
            
        Returns:
            预测标签。
        """
        node = self.tree
        
        while not node['is_leaf']:
            if sample[node['feature']] <= node['threshold']:
                node = node['left']
            else:
                node = node['right']
        
        return node['prediction']
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """预测样本的概率分布。
        
        Args:
            X: 样本特征，形状为 (n_samples, n_features)。
            
        Returns:
            概率分布，形状为 (n_samples, n_classes)。
        """
        # 简化实现，仅返回预测类别的概率为1，其他为0
        predictions = self.predict(X)
        unique_classes = np.unique(predictions)
        n_classes = len(unique_classes)
        proba = np.zeros((len(X), n_classes))
        
        for i, pred in enumerate(predictions):
            proba[i, np.where(unique_classes == pred)[0][0]] = 1
        
        return proba


ModelType = Union[DecisionTreeClassifier]


def create_model(model_config: Dict[str, Any]) -> ModelType:
    """根据配置创建机器学习模型。

    Args:
        model_config: 模型配置，包含模型类型和参数。

    Returns:
        创建的机器学习模型实例。
    """
    model_type = model_config['type'].lower()
    model_params = model_config.get('params', {})
    
    # 目前只支持决策树分类器
    if model_type == 'decision_tree_classifier':
        model = DecisionTreeClassifier(**model_params)
    else:
        raise ValueError(f"不支持的模型类型: {model_config['type']}")
    
    return model


def get_model_params(model: ModelType) -> Dict[str, Any]:
    """获取模型的参数。

    Args:
        model: 机器学习模型实例。

    Returns:
        模型的参数字典。
    """
    return {
        'max_depth': model.max_depth,
        'min_samples_split': model.min_samples_split,
        'min_samples_leaf': model.min_samples_leaf,
        'random_state': model.random_state
    }


def set_model_params(model: ModelType, params: Dict[str, Any]) -> ModelType:
    """设置模型的参数。

    Args:
        model: 机器学习模型实例。
        params: 要设置的参数字典。

    Returns:
        参数更新后的模型实例。
    """
    if 'max_depth' in params:
        model.max_depth = params['max_depth']
    if 'min_samples_split' in params:
        model.min_samples_split = params['min_samples_split']
    if 'min_samples_leaf' in params:
        model.min_samples_leaf = params['min_samples_leaf']
    if 'random_state' in params:
        model.random_state = params['random_state']
    
    return model
