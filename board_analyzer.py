from re import S
import copy

class BoardAnalyzer:
    def __init__(self, size = 19, block = 'x', blocknum = -2, empty = -1):
        self.board_size = size 
        self.block = block 
        self.blocknum = blocknum 
        self.empty = empty         
        self.boardnum = []        
        self.board = []
        self.current_player = 0        
        self.influencenum = []
        self.current_player_idx = 0#记录当前玩家索引（0-2）
        self.current_player = 'null'#存储实际颜色值

    def get_territory(self):
        '''计算黑白双方领地'''
        territory = {'black':0, 'white':0}
        visited = set()
        
        for y in range(self.rows):
            for x in range(self.cols):
                if (x,y) not in visited and not self.board[y][x]:
                    owner = self._evaluate_area(x, y, visited)
                    if owner:
                        territory[owner] += 1
        return territory

    def _evaluate_area(self, x, y, visited):
        # 实现领地判定算法
        border_colors = set()
        stack = [(x,y)]
        
        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in visited:
                continue
            visited.add((cx, cy))
            
            for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                nx, ny = cx+dx, cy+dy
                if 0<=nx<self.cols and 0<=ny<self.rows:
                    if self.board[ny][nx]:
                        border_colors.add(self.board[ny][nx])
                    else:
                        stack.append((nx, ny))
        
        return list(border_colors)[0] if len(border_colors) == 1 else None

    def updatenew(self, boardnum, board, current_player, current_player_idx):
        #更新数据
        self.boardnum  = copy.deepcopy(boardnum)
        self.board = copy.deepcopy(board)
        self.current_player = current_player        
        self.current_player_idx = current_player_idx

    def find_dead_groups(self, x, y):
        # 找出所有无气的敌方棋子组
        checked = set()    # `set()` 是 Python 内置函数，用于创建一个空的集合。集合是一种无序且不包含重复元素的数据结构。   # 这里创建 `checked` 集合，目的是用来记录已经检查过的棋子位置，避免重复检查。
        dead_groups = []
        
        # 检查四个方向的敌方棋子
        for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.board_size and 0 <= ny < self.board_size:#在地图范围内
                if self.board[ny][nx] != self.current_player and self.board[ny][nx] != self.block and (nx, ny) not in checked and self.board[ny][nx] is not None :#不是自己的颜色，且不在chesked,且不是空,并且不是障碍物，且没统计过
                    group = self.get_group(nx, ny)
                    checked.update(group)
                    if not self.has_liberties(*group[0]):#检察这颗棋子有没有气
                        dead_groups.append(group)#如果他没气就准备销毁他
        return dead_groups#最后再返回整串的死棋

    def get_group(self, x, y):
        # 获取相连的同色棋子组
        color = self.board[y][x]
        stack = [(x, y)]
        group = []
        visited = set()
        
        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in visited:
                continue
            visited.add((cx, cy))
            group.append((cx, cy))
            
            for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < self.board_size and 0 <= ny < self.board_size:
                    if self.board[ny][nx] == color:
                        stack.append((nx, ny))
        return group

    def has_liberties(self, x, y):
        # 深度优先搜索检测棋子组是否有气
        visited = set()
        stack = [(x, y)]
        
        while stack:
            cx, cy = stack.pop()
            for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < self.board_size and 0 <= ny < self.board_size:
                    if self.board[ny][nx] is None:#如果有空，则表明有气，故而返回真
                        return True
                    if self.board[ny][nx] == self.board[cy][cx] and (nx, ny) not in visited:#如果是同色
                        # 检查是否有相邻的同色棋子，若有则继续搜索
                        visited.add((nx, ny))
                        stack.append((nx, ny))
        return False

    def remove_group(self, group):
        for x, y in group:
            self.board[y][x] = None            
            self.boardnum[y][x] = self.empty
    def calculate_influence(self):
        # 计算每个位置的势力        
        self.influencenum = [[-1]*self.board_size for _ in range(self.board_size)]#先重置势力范围
        for x in range(self.board_size):
            for y in range(self.board_size):
                if self.board[y][x] is None:  # 如果这个位置是空的，划分势力
                    tempinfluence = [0, 0, 0, 0]#记录这个位置的势力                     
                        #检察他附近的棋子状况
                    for dx, dy in [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (1,1), (1,-1), (-1,1),
                                   (-2,0), (2,0), (0,-2), (0,2), (-2,-1), (-2,1), (2,-1), (2,1), (-1,-2), (-1,2),
                                   (1,-2), (1,2), (-3,0), (3,0), (0,-3), (0,3), (-3,-1), (-3,1), (3,-1), (3,1), (-1,-3), (-1,3), (1,-3), (1,3), 
                                   (-2,-2), (2,2), (2,-2), (-2,2), (-4,0), (4,0), (0,-4), (0,4)]:
                        nx, ny = x + dx, y + dy
                        if nx < 0 or nx >= self.board_size or ny < 0 or ny >= self.board_size:
                            continue
                        if self.boardnum[ny][nx] >= 0:  # 如果这个位置是某个玩家的棋子
                            abs_sum = 10 - (abs(nx - x) + abs(ny - y)) * 2  # 修正为相对坐标的绝对值和
                            tempinfluence[self.boardnum[ny][nx]] += abs_sum  # 这个位置的势力加上这个势力权值

                    max_influence = max(tempinfluence)  # 找出最大的势力
                    # 计算其他势力值的总和
                    other_influence_sum = sum(tempinfluence) - max_influence
                    # 找出最大势力值的索引
                    max_index = tempinfluence.index(max_influence)
                    # 判断最大势力的值是否比其他加起来都大
                    if max_influence > other_influence_sum + 1:  
                        self.influencenum[y][x] = max_index
                    else:
                        self.influencenum[y][x] = self.empty
                #else:
                #    self.influencenum[y][x] = self.empty
        return self.influencenum
        