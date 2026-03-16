import email
from queue import Empty
from re import A
from tempfile import tempdir
import tkinter as tk
from tkinter import messagebox
from ai_player import AI_Random
import ai_player
from board_analyzer import BoardAnalyzer
import board_analyzer
from external_ai_caller import ExternalAICaller
import threading
import time
import subprocess

class GoGame:
    def __init__(self, master, playernum=2, size=19, block_array=([(3,3), (15,15), (3,15), (15,3)]), ai_players=[0, 1]):     
        self.master = master        
        # 创建并启动线程
        feedback_train_thread = threading.Thread(target=self.run_feedback_train, daemon=True)
        feedback_train_thread.start()
        master.title('围棋游戏')

        self.playernum = playernum
        self.board_size = size                
        self.cell_size = 50
        self.canvas_size = size * 50 + self.cell_size
        self.block_array = block_array
        self.ai_players = ai_players if ai_players else []
        self.stone_radius = self.cell_size // 2 - 2
        self.influenceshow = False


        self.players = ['black', 'white', 'red', 'blue']
        self.block = 'x' #障碍物用负二标记
        self.blocknum = -2#障碍物用负二标记
        self.empty = -1 #空的用负一标记

        self.newstone = None
        
        self.current_player_idx = 0#记录当前玩家索引（0-2）
        self.current_player = self.players[self.current_player_idx]#存储实际颜色值
        self.board = [[None]*self.board_size for _ in range(self.board_size)]#存储棋子的位置
        self.boardnum = [[-1]*self.board_size for _ in range(self.board_size)]#存储棋子的位置
        self.influencenum = [[-1]*self.board_size for _ in range(self.board_size)]#存储每个位置的影响力

        self.analyzer = BoardAnalyzer(self.board_size, self.block, self.blocknum, self.empty)        
        self.ai = AI_Random(self.analyzer, self.board_size, self.block, self.blocknum, self.empty)
        # 创建左右分栏容器
        self.paned_window = tk.PanedWindow(master, orient=tk.HORIZONTAL)
        self.paned_window.pack(fill=tk.BOTH, expand=1)

        # 左侧棋盘区域
        self.canvas = tk.Canvas(self.paned_window, width=self.canvas_size, height=self.canvas_size)
        self.paned_window.add(self.canvas)

        # 右侧控制面板
        self.right_panel = tk.Frame(self.paned_window, width=120)
        self.paned_window.add(self.right_panel)

        # 添加测试按钮
        # 设置字体样式，加粗加大
        button_font = ("Arial", 20, "bold")
        self.test_btn = tk.Button(self.right_panel, text="完全随机AI", command=self.on_button1_click, width=10, height=1, font=button_font)
        self.test_btn.pack(pady=20)          
        self.test_btn = tk.Button(self.right_panel, text="优先杀敌", command=self.on_button2_click, width=10, height=1, font=button_font)
        self.test_btn.pack(pady=20)
        self.test_btn = tk.Button(self.right_panel, text="优先自保", command=self.on_button3_click, width=10, height=1, font=button_font)
        self.test_btn.pack(pady=20)
        self.test_btn = tk.Button(self.right_panel, text="综合", command=self.on_button4_click, width=10, height=1, font=button_font)
        self.test_btn.pack(pady=20)
        self.test_btn = tk.Button(self.right_panel, text="计分", command=self.on_button5_click, width=10, height=1, font=button_font)
        self.test_btn.pack(pady=20)
        self.test_btn = tk.Button(self.right_panel, text="势力范围", command=self.on_button6_click, width=10, height=1, font=button_font)
        self.test_btn.pack(pady=20)
        # 创建滚动条
        self.scrollbar = tk.Scrollbar(self.right_panel)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 创建文本输出框
        self.output_text = tk.Text(self.right_panel, width=20, yscrollcommand=self.scrollbar.set)
        self.output_text.pack(pady=10)

        # 配置滚动条
        self.scrollbar.config(command=self.output_text.yview)

        self.draw_board(self.board_size, self.board_size)
        self.draw_markers(self.block_array)  # 绘制障碍物        
        self.checkai()
        self.canvas.bind('<Button-1>', self.place_stone)
    #初始化画棋盘，只执行一次  
    def draw_board(self, rows, cols):
        self.canvas.delete('all')
        # 动态尺寸计算
        # 绘制水平网格线
        for y in range(rows):
            y_pos = (y + 1) * self.cell_size
            self.canvas.create_line(
                self.cell_size, y_pos,
                self.canvas_size - self.cell_size, y_pos,
                width=1
            )
        # 绘制垂直网格线
        for x in range(cols):
            x_pos = (x + 1) * self.cell_size
            self.canvas.create_line(
                x_pos, self.cell_size,
                x_pos, self.canvas_size - self.cell_size,
                width=1
            )



    #监听鼠标的事件
    def on_button1_click(self):
        (x, y) = self.ai.make_move1(self.boardnum, self.board)
        self.move_stone(x, y)
        self.checkai()  
    def on_button2_click(self):
        (x, y) = self.ai.make_move2(self.boardnum, self.board ,self.current_player_idx, self.current_player)
        self.move_stone(x, y)
        self.checkai()  
    def on_button3_click(self):
        (x, y) = self.ai.make_move3(self.boardnum, self.board ,self.current_player_idx, self.current_player)
        self.move_stone(x, y)
        self.checkai()  
    def on_button4_click(self):
        (x, y) = self.ai.make_move4(self.boardnum, self.board ,self.current_player_idx, self.current_player)
        self.move_stone(x, y)
        self.checkai()  
    def on_button5_click(self):
        self.analyzer.updatenew(self.boardnum, self.board, self.current_player, self.current_player_idx)#更新分析器
        self.influencenum = self.analyzer.calculate_influence()
        numblack = 0
        numwhite = 0
        numred = 0
        numblue = 0
        for row in self.influencenum:
            for item in row:
                if item == 0:
                    numblack += 1
                elif item == 1:
                    numwhite += 1
                elif item == 2:
                    numred += 1
                elif item == 3:
                    numblue += 1
        self.output_text.insert(tk.END, f"黑: {numblack}\n白: {numwhite}\n红: {numred}\n蓝: {numblue}\n")
        self.output_text.see(tk.END)
    
    def on_button6_click(self):
        #先判断现在有没有显示势力范围
        if self.influenceshow == True:
            self.influenceshow = False
            for y in range(self.board_size):
                for x in range(self.board_size):
                    self.canvas.delete(f"influence_{x}_{y}")
        else:
            self.influenceshow = True
            self.update_influence()

    def place_stone(self, event):
        x = (event.x + self.cell_size//2) // self.cell_size - 1
        y = (event.y + self.cell_size//2) // self.cell_size - 1
        self.move_stone(x, y)
        self.checkai()  


    def move_stone(self, x, y):
        # 判断是否在棋盘范围内且该位置没有棋子
        killenemy = 0 # 杀敌数
        if 0 <= x < self.board_size and 0 <= y < self.board_size and not self.board[y][x]:
            # 记录当前玩家的棋子位置
            self.board[y][x] = self.current_player
            self.boardnum[y][x] = self.current_player_idx
            # 检查并删除无气的敌方棋子组
            self.analyzer.updatenew(self.boardnum, self.board, self.current_player, self.current_player_idx)#更新分析器
            dead_groups = self.analyzer.find_dead_groups(x, y)
            for group in dead_groups:
                for tx, ty in group:
                    self.board[ty][tx] = None            
                    self.boardnum[ty][tx] = self.empty
                    # 删除画布上的棋子
                    self.canvas.delete(f"stone_{tx}_{ty}")
                    killenemy += 1  # 杀敌数加1                   
            
            self.analyzer.updatenew(self.boardnum, self.board, self.current_player, self.current_player_idx)#更新分析器
            # 检查自杀规则
            if not self.analyzer.has_liberties(x, y):
                self.board[y][x] = None# 撤销自杀落子                
                self.boardnum[y][x] = self.empty
                tk.messagebox.showwarning("提示", "落子无效")
                return -1
            else:#如果没有自杀
                self.draw_stone(x, y)#画图               
                self.analyzer.updatenew(self.boardnum, self.board, self.current_player, self.current_player_idx)#更新分析器
                self.influencenum = self.analyzer.calculate_influence()
                #self.update_influence()
                self.current_player_idx = (self.current_player_idx + 1) % self.playernum#转到一个玩家
                self.current_player = self.players[self.current_player_idx]#颜色也转到下一个玩家
                self.output_text.insert(tk.END, f"({x + 1}, {y + 1})\n当前玩家: {self.current_player}\n")
                self.output_text.see(tk.END)                   
                return killenemy     
        else:            
            return -1           


    def update_influence(self):
        for y in range(len(self.influencenum)):
            for x in range(len(self.influencenum[y])):
                if self.influencenum[y][x] >= 0: 
                    self.draw_influence(x, y, self.influencenum[y][x])
                elif self.influencenum[y][x] == self.empty:
                    self.canvas.delete(f"influence_{x}_{y}")

        

    def draw_markers(self, coordinates):
        #绘制障碍物
        marker_size = self.cell_size#三角形的大小
        for x, y in coordinates:
            self.board[y][x] = self.block#把这个点标记为障碍物
            self.boardnum[y][x] = self.blocknum
            cx = (x + 1) * self.cell_size
            cy = (y + 1) * self.cell_size
            # 绘制等边三角形（顶点向上）
            self.canvas.create_polygon(
                cx, cy - marker_size//2,
                cx - marker_size//2, cy + marker_size//2,
                cx + marker_size//2, cy + marker_size//2,
                fill='green', outline='black', tags='marker'
            )

    def draw_stone(self, x, y):
        # 绘制棋子
        cx = (x + 1) * self.cell_size
        cy = (y + 1) * self.cell_size
        color_map = {'black': 'black', 'white': 'white', 'red': '#ff0000', 'blue': '#0000ff'}
        color = color_map[self.current_player]
        # 绘制棋子
        self.canvas.create_oval(cx - self.stone_radius, cy - self.stone_radius,
                            cx + self.stone_radius, cy + self.stone_radius,
                            fill=color, tags=("stone", f"stone_{x}_{y}")
        )
        # 删除上一个棋子的黄色圈
        if self.newstone:
            self.canvas.delete(f"newstone_{self.newstone[0]}_{self.newstone[1]}")
        # 在最新的棋子外面绘制黄色的圈圈
        self.newstone = (x, y)
        yellow_circle_radius = self.stone_radius + 2  # 让黄色圈稍微大一点
        # 设置线条宽度为 5，使圈圈变粗
        self.canvas.create_oval(cx - yellow_circle_radius, cy - yellow_circle_radius,
                                cx + yellow_circle_radius, cy + yellow_circle_radius,
                                outline='yellow', fill='', tags=("newstone", f"newstone_{x}_{y}"), width=5)

    def draw_influence(self, x, y, influencenum):
        # 绘制空心圆圈表示势力
        cx = (x + 1) * self.cell_size
        cy = (y + 1) * self.cell_size            
        color_map = {0: 'black', 1: 'white', 2: '#ff0000', 3: '#0000ff'}
        color = color_map[influencenum]
        self.canvas.create_oval(            
            cx - self.stone_radius, cy - self.stone_radius,
            cx + self.stone_radius, cy + self.stone_radius,
            outline=color, fill='', tags=("influence", f"influence_{x}_{y}"), width=5  
        )
    #检查当前玩家是否是AI玩家
    def checkai(self):
        if self.current_player_idx in self.ai_players:           
            myai=ExternalAICaller(ai_command='predict.py')
            x, y = myai.get_ai_move(self.boardnum, self.players[self.current_player_idx])
            killenemy = self.move_stone(x, y)
            # 启动异步线程
            feedback_thread = threading.Thread(target=self.async_feedback_calculation, args=(myai, killenemy, self.boardnum,self.board, self.players[self.current_player_idx]), daemon=True)
            feedback_thread.start()
            if(killenemy == -1):#如果下棋失败
                # 启动异步线程运行feedback_and_train.py，更新AI模型            
                feedback_train_thread = threading.Thread(target=self.run_feedback_train, daemon=True)
                feedback_train_thread.start()
            # 使用after方法在主线程中延迟调用checkai，实现循环运行
            self.master.after(100, self.checkai)

    # 启动异步线程运行feedback_and_train.py，更新AI模型
    @staticmethod
    def run_feedback_train():
        try:
            # 在myai目录下执行feedback_and_train.py脚本
            subprocess.run(
                ['python', 'feedback_and_train.py'],
                capture_output=True,
                text=True,
                timeout=30,
                cwd='d:/treaweiqi/myai'
            )         
        except Exception as e:
            print(f"运行feedback_and_train.py时出错: {e}")    
      
    @staticmethod
    def async_feedback_calculation(inputai, inputkillenemy, inputboardnum, inputboard, inputcurrent_player):
        tempai = inputai
        tempkillenemy = inputkillenemy
        tempboardnum = inputboardnum
        tempboard = inputboard
        tempcurrent_player = inputcurrent_player
        record_id = tempai._last_record_id
        if tempkillenemy == -1:#下棋失败
            tempai._provide_feedback(record_id, feedback_score = -100)#提供反馈
        else:#下棋成功
            score = tempai.calculate_feedback_score(tempkillenemy,tempboardnum, tempboard, tempcurrent_player)
            tempai._provide_feedback(record_id, feedback_score = score)#提供反馈
        tempai = None    


if __name__ == '__main__':
    root = tk.Tk()
    #root.title('围棋游戏')
    game = GoGame(root)
    root.mainloop()