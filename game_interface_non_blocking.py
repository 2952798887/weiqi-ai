import tkinter as tk
import threading
from go_game import GoGame

# 全局游戏实例
_game_instance = None
# 游戏主窗口
_root = None
# 主循环线程
_mainloop_thread = None


def _run_mainloop():
    """
    在后台线程中运行主循环
    """
    if _root is not None:
        _root.mainloop()


def init_game(playernum=2, size=19, block_array=[], ai_players=None):
    """
    初始化游戏（非阻塞版本）
    
    参数:
        playernum: 玩家数量 (2-4)
        size: 棋盘大小 (5-25)
        block_array: 障碍物位置列表
        ai_players: AI玩家索引列表
    """
    global _game_instance, _root, _mainloop_thread
    
    # 检查是否已初始化
    if _game_instance is not None:
        print("游戏已初始化，无需重复调用")
        return
    
    # 创建主窗口
    _root = tk.Tk()
    
    # 创建游戏实例
    _game_instance = GoGame(
        _root,
        playernum=playernum,
        size=size,
        block_array=block_array,
        ai_players=ai_players
    )
    
    # 在后台线程中启动主循环
    _mainloop_thread = threading.Thread(target=_run_mainloop, daemon=True)
    _mainloop_thread.start()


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
        # 使用after方法在主循环线程中执行move_stone
        _root.after(0, lambda: _game_instance.move_stone(x, y))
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


def destroy_game():
    """
    销毁游戏实例
    """
    global _game_instance, _root, _mainloop_thread
    
    if _root is not None:
        _root.after(0, _root.destroy)
        _root = None
    
    _game_instance = None
    _mainloop_thread = None


# 示例用法
if __name__ == "__main__":
    # 初始化游戏
    init_game(playernum=2, size=19)
    
    # 示例：放置一些棋子
    import time
    time.sleep(1)  # 等待游戏初始化
    move_stone(9, 9)  # 在中心放置棋子
    time.sleep(1)
    move_stone(10, 10)  # 在相邻位置放置棋子
    
    # 保持程序运行
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        destroy_game()
