#!/usr/bin/env python3
"""
测试external_ai_caller.py中的myai集成功能
"""

from external_ai_caller import ExternalAICaller

def test_myai_integration():
    """
    测试myai集成功能
    """
    print("测试myai集成功能...")
    
    # 创建ExternalAICaller实例
    ai_caller = ExternalAICaller(
        ai_command='predict.py'
    )
    
    # 创建一个简单的5x5棋盘状态
    # -2: 障碍物, -1: 空位置, 0: 玩家1的棋子, 1: 玩家2的棋子
    board_state = [
        [-1, -1, -1, -1, -1],
        [-1, 0, -1, 1, -1],
        [-1, -1, -1, -1, -1],
        [-1, 1, -1, 0, -1],
        [-1, -1, -1, -1, -1]
    ]
    
    current_player = 'black'  # 当前玩家
    
    try:
        # 获取AI落子
        x, y = ai_caller.get_ai_move(board_state, current_player)
        
        print(f"测试成功！")
        print(f"棋盘状态: {board_state}")
        print(f"当前玩家: {current_player}")
        print(f"AI落子坐标: ({x}, {y})")
        
        return True
    except Exception as e:
        print(f"测试失败: {e}")
        return False

if __name__ == "__main__":
    test_myai_integration()