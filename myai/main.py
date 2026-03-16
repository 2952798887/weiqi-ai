#!/usr/bin/env python3
"""主入口文件，负责程序的初始化、配置加载和核心流程控制。

程序流程：
1. 加载配置
2. 数据处理
3. 模型创建
4. 模型训练
5. 模型评估
6. 结果输出
"""

import argparse
import json
from typing import Dict, Any

from data_processing import load_data, preprocess_data, split_data
from model import create_model
from training import train_model
from evaluation import evaluate_model
from utils import setup_logger, save_model, load_model
from device_utils import set_device, get_device, is_gpu_available


def load_config(config_path: str) -> Dict[str, Any]:
    """加载配置文件。

    Args:
        config_path: 配置文件路径。

    Returns:
        配置字典。
    """
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    return config


def parse_arguments() -> argparse.Namespace:
    """解析命令行参数。

    Returns:
        解析后的命令行参数。
    """
    parser = argparse.ArgumentParser(description='模块化机器学习应用程序')
    parser.add_argument('--config', type=str, default='config.json',
                        help='配置文件路径')
    parser.add_argument('--model_path', type=str, default=None,
                        help='预训练模型路径，用于评估或微调')
    parser.add_argument('--mode', type=str, default='train',
                        choices=['train', 'evaluate'],
                        help='运行模式：训练或评估')
    return parser.parse_args()


def main() -> None:
    """主函数，执行程序的核心流程。"""
    # 解析命令行参数
    args = parse_arguments()
    
    # 加载配置
    config = load_config(args.config)
    
    # 设置计算设备
    compute_config = config.get('compute', {})
    device_type = compute_config.get('device', 'cpu')
    gpu_id = compute_config.get('gpu_id', 0)
    
    # 检查GPU是否可用
    if device_type == 'gpu' and not is_gpu_available():
        print('警告: GPU不可用，将使用CPU进行计算')
        device_type = 'cpu'
    
    set_device(device_type, gpu_id)
    
    # 设置日志
    logger = setup_logger('ml_app', config.get('logging', {}))
    logger.info('开始执行机器学习应用程序')
    logger.info(f'配置文件: {args.config}')
    logger.info(f'运行模式: {args.mode}')
    logger.info(f'使用设备: {get_device()}')
    
    try:
        # 数据处理流程
        logger.info('开始数据处理')
        raw_data = load_data(config['data']['raw_data_path'])
        processed_data = preprocess_data(raw_data, config['data']['preprocessing'])
        train_data, val_data, test_data = split_data(processed_data, 
                                                    config['data']['split_ratio'])
        logger.info(f'数据处理完成，训练集大小: {len(train_data)}, '\
                   f'验证集大小: {len(val_data)}, 测试集大小: {len(test_data)}')
        
        # 模型创建
        logger.info('开始创建模型')
        model = create_model(config['model'])
        logger.info(f'模型创建完成: {model}')
        
        if args.mode == 'train':
            # 模型训练
            logger.info('开始模型训练')
            trained_model = train_model(model, train_data, val_data, 
                                       config['training'])
            logger.info('模型训练完成')
            
            # 保存模型
            if config['model'].get('save_path'):
                logger.info(f'准备保存模型至: {config["model"]["save_path"]}')
                save_model(trained_model, config['model']['save_path'])
                logger.info(f'模型已保存至: {config["model"]["save_path"]}')
            
            # 模型评估
            logger.info('开始模型评估')
            metrics = evaluate_model(trained_model, test_data, config['evaluation'])
            logger.info(f'模型评估完成，指标: {metrics}')
        
        elif args.mode == 'evaluate':
            # 加载预训练模型
            if args.model_path:
                logger.info(f'加载预训练模型: {args.model_path}')
                model = load_model(args.model_path)
            
            # 模型评估
            logger.info('开始模型评估')
            metrics = evaluate_model(model, test_data, config['evaluation'])
            logger.info(f'模型评估完成，指标: {metrics}')
        
        logger.info('机器学习应用程序执行完成')
        
    except Exception as e:
        logger.exception(f'程序执行过程中发生错误: {e}')
        raise


if __name__ == '__main__':
    main()
