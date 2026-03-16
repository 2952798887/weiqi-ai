import random
from typing import Self
import copy

class AI_Random:
    def __init__(self, analyzer, size = 19, block = 'x', blocknum = -2, empty = -1):
        self.board_size = size 
        self.block = block 
        self.blocknum = blocknum 
        self.empty = empty         

        self.boardnum = []        
        self.board = []    
        self.tempboardnum = []        
        self.tempboard = []

        self.current_player_idx = 0
        self.analyzer = analyzer        
        self.current_player = 'null'#存储实际颜色值
        self.influence = []
        self.scorecalculat1 = 0#得分计算参数，己方旗子得分
        self.scorecalculat2 = 0#得分计算参数，敌方旗子得分
        self.scorecalculat3 = 0#得分计算参数，己方势力得分  
        self.scorecalculat4 = 0#得分计算参数，敌方势力得分
        self.liberties11 = 0#得分计算参数，己方一口气得分
        self.liberties12 = 0#得分计算参数，己方两口气得分
        self.liberties21 = 0#得分计算参数，敌方一口气得分
        self.liberties22 = 0#得分计算参数，敌方两口气得分


    def make_move1(self, boardnum, board):
        self.boardnum = copy.deepcopy(boardnum)
        self.board = copy.deepcopy(board)
        # 随机生成 x 和 y 坐标，范围是 0 到 b
        while True:
            x = random.randint(0, self.board_size - 1)
            y = random.randint(0, self.board_size - 1)
            if self.boardnum[x][y] == self.empty:
                break
        return (x , y)

    #杀敌优先
    def make_move2(self, boardnum, board ,current_player_idx, current_player):
        
        self.boardnum = copy.deepcopy(boardnum)
        self.board = copy.deepcopy(board)
        self.current_player_idx = current_player_idx    
        self.current_player = current_player       
        
        #更新计分规则
        self.scorecalculat1 = 10#得分计算参数，己方旗子得分
        self.scorecalculat2 = 1000#得分计算参数，敌方旗子得分
        self.scorecalculat3 = 1#得分计算参数，己方势力得分  
        self.scorecalculat4 = 1#得分计算参数，敌方势力得分
        self.liberties11 = 500#得分计算参数，己方一口气得分
        self.liberties12 = 20#得分计算参数，己方两口气得分
        self.liberties21 = 100#得分计算参数，敌方一口气得分
        self.liberties22 = 10#得分计算参数，敌方两口气得分

        influenceall = self.test_stone()         
        return self.get_maxscore(influenceall)
    #自保优先
    def make_move3(self, boardnum, board ,current_player_idx, current_player):
        self.boardnum = copy.deepcopy(boardnum)
        self.board = copy.deepcopy(board)
        self.current_player_idx = current_player_idx    
        self.current_player = current_player      

        #更新计分规则
        self.scorecalculat1 = 10#得分计算参数，己方旗子得分
        self.scorecalculat2 = 0#得分计算参数，敌方旗子得分
        self.scorecalculat3 = 1#得分计算参数，己方势力得分  
        self.scorecalculat4 = 0#得分计算参数，敌方势力得分
        self.liberties11 = 500#得分计算参数，己方一口气得分
        self.liberties12 = 10#得分计算参数，己方两口气得分
        self.liberties21 = 0#得分计算参数，敌方一口气得分
        self.liberties22 = 0#得分计算参数，敌方两口气得分

        influenceall = self.test_stone()         
        return self.get_maxscore(influenceall)
    #综合
    def make_move4(self, boardnum, board ,current_player_idx, current_player):
        self.boardnum = copy.deepcopy(boardnum)
        self.board = copy.deepcopy(board)
        self.current_player_idx = current_player_idx    
        self.current_player = current_player      

        #更新计分规则
        self.scorecalculat1 = 10#得分计算参数，己方旗子得分
        self.scorecalculat2 = 200#得分计算参数，敌方旗子得分
        self.scorecalculat3 = 2#得分计算参数，己方势力得分  
        self.scorecalculat4 = 1#得分计算参数，敌方势力得分
        self.liberties11 = 500#得分计算参数，己方一口气得分
        self.liberties12 = 20#得分计算参数，己方两口气得分
        self.liberties21 = 100#得分计算参数，敌方一口气得分
        self.liberties22 = 10#得分计算参数，敌方两口气得分

        influenceall = self.test_stone()         
        return self.get_maxscore(influenceall)

    def count_liberties_of_player(self, current_player, current_player_idx):
        #检察当前棋盘有没有棋子马上死的
        liberties_count = 0
        visited = set()    # 这里创建 `visited` 集合，目的是用来记录已经检查过的棋子位置，避免重复检查。
        group = []
        current_player = current_player
        current_player_idx = current_player_idx
        for x in range(self.board_size):
            for y in range(self.board_size):
                if self.tempboardnum[y][x] == current_player_idx and (x, y) not in visited:#如果是自己的棋子且没统计过
                    self.analyzer.updatenew(self.tempboardnum, self.tempboar, current_player, current_player_idx)#更新分析器          
                    group =  self.analyzer.get_group(x, y)#找到连着的棋子    
                    for item in group:
                        visited.add(item)
                    # 检查每个棋子组的气数，并根据气数增加相应的得分
                    liberties = self.check_adjacent_cells(group)
                    if liberties == 1:
                        if self.current_player == current_player:#看看现在是自己的棋子还是别人的，加分还是减分
                            liberties_count -= self.liberties11
                        else:
                            liberties_count += self.liberties21
                    elif liberties == 2:
                        if self.current_player == current_player:#看看现在是自己的棋子还是别人的，加分还是减分
                            liberties_count -= self.liberties12
                        else:
                            liberties_count += self.liberties22
        return liberties_count
    def check_adjacent_cells(self, group):
        # 检查这组棋子有多少气
        liberties_count = 0
        for coord in group:
            x, y = coord
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.board_size and 0 <= ny < self.board_size:
                    if self.tempboardnum[ny][nx] == self.empty:
                        liberties_count += 1
        return liberties_count
    def test_stone(self):
        influenceall = set()
        self.tempboardnum = copy.deepcopy(self.boardnum)
        self.tempboard = copy.deepcopy(self.board)
        #循环测试每一个点，并计算下到这里的势力影响
        for x in range(self.board_size):
            for y in range(self.board_size):
                if self.boardnum[y][x] == self.empty:  # 如果这个位置是空的，进行测试
                    self.tempboardnum = copy.deepcopy(self.boardnum)#先还原
                    self.tempboardnum[y][x] = self.current_player_idx  # 假设这个位置是当前玩家的棋子
                    self.tempboar = copy.deepcopy(self.board)
                    self.tempboar[y][x] = self.current_player              
                    self.analyzer.updatenew(self.tempboardnum, self.tempboar, self.current_player, self.current_player_idx)#更新分析器    
                    dead_groups = self.analyzer.find_dead_groups(x, y)    
                    #删掉死棋      
                    for group in dead_groups:
                        for tx, ty in group:
                            self.tempboard[ty][tx] = None            
                            self.tempboardnum[ty][tx] = self.empty
                    self.analyzer.updatenew(self.tempboardnum, self.tempboar, self.current_player, self.current_player_idx)#更新分析器      
                    if self.analyzer.has_liberties(x, y):#如果不是自杀
                        self.analyzer.updatenew(self.tempboardnum, self.tempboar, self.current_player, self.current_player_idx)#更新分析器      
                        self.influence = self.analyzer.calculate_influence()
                        #计算剩余的气
                        otherscore = 0
                        player_indices = [0, 1, 2, 3]
                        player_identifiers = ['black', 'white', 'red', 'blue']
                        for idx, player in zip(player_indices, player_identifiers):
                            otherscore += self.count_liberties_of_player(player, idx)                        
                        influenceall.add((x,y,self.calculate_score() + otherscore))
        return influenceall 

    
    def calculate_score(self):
        score = 0
        for row in self.tempboardnum:
            for cell in row:
                if cell == self.current_player_idx:
                    score += self.scorecalculat1
                elif cell >= 0:#是其他势力的棋子
                    score -= self.scorecalculat2
        for row in self.influence:
            for cell in row:
                if cell == self.current_player_idx:
                    score += self.scorecalculat3
                elif cell >= 0:#是其他势力的势力
                    score -= self.scorecalculat4
        return score
    
    def get_maxscore(self, influenceall):
        rx = 0
        ry = 0
        influenceall = influenceall
        if influenceall:
            max_score_item = max(influenceall, key=lambda item: item[2])
            rx, ry, _ = max_score_item
        return (rx , ry)