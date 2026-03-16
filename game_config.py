import tkinter as tk
from tkinter import ttk
from go_game import GoGame
import random  # 导入random模块，确保代码能使用随机数生成函数

class GameConfigurator:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title('游戏设置')
        
        # 玩家数量选择
        ttk.Label(self.root, text='玩家数量(2-4):').grid(row=0, column=0, padx=5, pady=5)
        self.player_count = tk.Spinbox(self.root, from_=2, to=4, width=5)
        self.player_count.grid(row=0, column=1, padx=5, pady=5)
        
        # AI玩家选择
        ttk.Label(self.root, text='AI玩家:').grid(row=1, column=0, padx=5, pady=5)
        ai_frame = ttk.Frame(self.root)
        ai_frame.grid(row=1, column=1)
        self.ai1 = tk.BooleanVar(value=False)
        self.ai2 = tk.BooleanVar(value=False)
        self.ai3 = tk.BooleanVar(value=False)
        self.ai4 = tk.BooleanVar(value=False)
        ttk.Checkbutton(ai_frame, text='AI1', variable=self.ai1).grid(row=0, column=0, padx=5)
        ttk.Checkbutton(ai_frame, text='AI2', variable=self.ai2).grid(row=0, column=1, padx=5)
        ttk.Checkbutton(ai_frame, text='AI3', variable=self.ai3).grid(row=0, column=2, padx=5)
        ttk.Checkbutton(ai_frame, text='AI4', variable=self.ai4).grid(row=0, column=3, padx=5)
        
        # 棋盘尺寸设置
        # 统一尺寸设置
        ttk.Label(self.root, text='棋盘大小(5-25):').grid(row=2, column=0, padx=5, pady=5)
        self.size = tk.Spinbox(self.root, from_=5, to=25, width=5)
        self.size.delete(0, 'end')
        self.size.insert(0, '19')
        self.size.grid(row=2, column=1)



        # 游戏类型选择
        self.game_type = tk.StringVar(value='空的')  # 初始化时自动选择第一个选项
        ttk.Label(self.root, text='游戏模式:').grid(row=3, column=0, pady=10)
        type_frame = ttk.Frame(self.root)
        type_frame.grid(row=3, column=1)
        for i, t in enumerate(['空的', '默认星位', '一夫当关' , '随机生成']):
            ttk.Radiobutton(type_frame, text=t, variable=self.game_type, value=t).grid(row=0, column=i)
        
        #随机数大小
        ttk.Label(self.root, text='障碍物个数(10-100):').grid(row=4, column=0, padx=5, pady=5)
        self.blocknum = tk.Spinbox(self.root, from_=10, to=100, width=5)
        self.blocknum.delete(0, 'end')
        self.blocknum.insert(0, '50')
        self.blocknum.grid(row=4, column=1)

        # 开始按钮
        self.start_btn = ttk.Button(self.root, text='开始游戏', command=self.start_game)
        self.start_btn.grid(row=5, columnspan=2, pady=10)
        
    def start_game(self):        
        # 获取用户选择的参数
        try:
            players = int(self.player_count.get())
            players = max(2, min(4, players))
        except:
            players = 2
        try:
            size = int(self.size.get())
            size = max(5, min(25, size))
        except:            
            size = 19
        try:
            blocknum = int(self.blocknum.get())
            blocknum = max(10, min(100, blocknum))
        except:
            blocknum = 50
        if blocknum > size*size // 4:#障碍物太多
            blocknum = size*size // 4

        block_array = []
        game_type = self.game_type.get()   
        if game_type == '空的':
            block_array = [];
            pass
        elif game_type == '默认星位':      
            temp = 4
            for i in range(blocknum // 4 - 1):                    
                block_array.append((temp, temp))
                block_array.append((size - temp, temp))
                block_array.append((temp, size - temp))
                block_array.append((size - temp, size - temp))
                temp += 4           

        elif game_type == '一夫当关':
            temp = 4
            for i in range(blocknum // 2 - 1):                    
                block_array.append((temp + i, temp))
                block_array.append((size - temp - i, size - temp))   
                if temp + i >= size - temp:
                    break            
            pass
        elif game_type == '随机生成':
            for i in range(blocknum):            
                x = random.randint(0, size - 1)
                y = random.randint(0, size - 1)
                if (x, y) not in block_array:
                    block_array.append((x, y))
                else:
                    i -= 1
            pass
        self.root.destroy()
        
        # 获取AI玩家状态
        ai_players = []
        if self.ai1.get():
            ai_players.append(0)  # AI1对应玩家索引0
        if self.ai2.get():
            ai_players.append(1)  # AI2对应玩家索引1
        if self.ai3.get():
            ai_players.append(2)  # AI3对应玩家索引2
        if self.ai4.get():
            ai_players.append(3)  # AI4对应玩家索引3
        
        newroot = tk.Tk()
        game = GoGame(
            newroot,
            playernum=players,
            size=size,
            block_array=block_array,
            ai_players=ai_players
        )
        newroot.mainloop()      
          
    def run(self):
        self.root.mainloop()

if __name__ == '__main__':
    configurator = GameConfigurator()
    configurator.run()