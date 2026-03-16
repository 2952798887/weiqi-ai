import tkinter as tk
from go_game import GoGame

# 全局游戏实例
_game_instance = None


def init_game(playernum=2, size=19, block_array=[], ai_players=None):
    """
    初始化游戏
    
    参数:
        playernum: 玩家数量 (2-4)
        size: 棋盘大小 (5-25)
        block_array: 障碍物位置列表
        ai_players: AI玩家索引列表
    """
    global _game_instance
    
    # 创建主窗口
    root = tk.Tk()
    
    # 创建游戏实例
    _game_instance = GoGame(
        root,
        playernum=playernum,
        size=size,
        block_array=block_array,
        ai_players=ai_players
    )
    
    # 启动主循环
    root.mainloop()


def move_stone(x, y):
    """
    在指定位置放置棋子
    
    参数:
        x: 棋盘X坐标
        y: 棋盘Y坐标
    
    返回:
        bool: 放置成功返回True，否则返回False
    """
    global _game_instance
    
    if _game_instance is None:
        print("游戏尚未初始化，请先调用init_game")
        return False
    
    try:
        _game_instance.move_stone(x, y)
        return True
    except Exception as e:
        print(f"放置棋子失败: {e}")
        return False


def get_game_instance():
    """
    获取当前游戏实例
    
    返回:
        GoGame: 当前游戏实例，如果未初始化则返回None
    """
    return _game_instance


# 示例用法
if __name__ == "__main__":
    # 初始化游戏
    init_game(playernum=2, size=19)
