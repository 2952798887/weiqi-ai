import json
import time
from board_analyzer import BoardAnalyzer

class ExternalAICaller:
    def __init__(self, ai_command='predict.py'):
        """
        myai调用器，用于调用myai脚本获取AI落子
        
        参数:
            ai_command: myai脚本路径，默认值为'predict.py'
        """
        self.ai_command = ai_command
        
        # myai相关属性，用于存储预测结果和记录ID
        self._last_record_id = None
        self._last_prediction = None
        self._last_board_size = None
        
        # 计分权重参数
        self.capture_weight = 500        # 吃子权重
        self.survival_weight = 10        # 存活权重
        self.liberty1_weight = -5       # 己方一口气权重
        self.liberty2_weight = -2       # 己方两口气权重
        self.enemy_liberty1_weight = 10 # 敌方一口气权重
        self.enemy_liberty2_weight = 5  # 敌方两口气权重
        self.influence_weight = 1       # 势力范围权重
        self.group_size_weight = 2       # 相连棋子的权重

        # 初始化棋盘分析器
        self.analyzer = BoardAnalyzer()
        
        # 历史记录，用于存储最近几次的落子位置和反馈结果
        # 格式: [(x1, y1, feedback1), (x2, y2, feedback2), ...]
        self.history = []
        self.max_history_length = 3  # 最多保存3条历史记录
        
    def get_ai_move(self, board_state, current_player):
        """
        获取myai的落子位置
        
        参数:
            board_state: 棋盘状态（二维数组）
            current_player: 当前玩家
            
        返回:
            tuple: (x, y) 落子坐标
        """
        return self._call_myai(board_state, current_player)
    
    def _get_random_move(self, board_state):
        """
        生成随机落子位置（当AI调用失败时使用）
        
        参数:
            board_state: 棋盘状态
            
        返回:
            tuple: (x, y) 落子坐标
        """
        import random
        
        size = len(board_state) if board_state else 19
        return (random.randint(0, size - 1), random.randint(0, size - 1))
    
    def _call_myai(self, board_state, current_player):
        """
        调用myai脚本获取AI落子
        
        参数:
            board_state: 棋盘状态
            current_player: 当前玩家
            
        返回:
            tuple: (x, y) 落子坐标
        """
        import subprocess
        
        if not self.ai_command:
            raise ValueError("myai脚本路径未设置")
        
        try:
            # 获取棋盘大小
            board_size = len(board_state) if board_state else 19
            
            # 玩家颜色到编号的映射
            player_map = {'black': 0, 'white': 1, 'red': 2, 'blue': 3}
            # 将当前玩家转换为编号
            current_player_num = player_map.get(current_player, 0)
            
            # 基础特征：当前玩家编号 + 棋盘状态
            flattened_board = [current_player_num] + [item for row in board_state for item in row]
            
            # 添加位置有效性标记：标记每个位置是否为空（可以落子）
            # 1表示可以落子，0表示不可以落子
            validity_mask = [1 if item == -1 else 0 for row in board_state for item in row]
            flattened_board.extend(validity_mask)
            
            # 添加历史信息：最近几次的落子位置和反馈结果
            # 对于每条历史记录，添加x坐标、y坐标和反馈结果
            # 如果历史记录不足max_history_length条，用-1填充
            history_features = []
            for i in range(self.max_history_length):
                if i < len(self.history):
                    x, y, feedback = self.history[i]
                    history_features.extend([x, y, feedback])
                else:
                    # 用-1填充缺失的历史记录
                    history_features.extend([-1, -1, -1])
            flattened_board.extend(history_features)
            
            # 构建命令和参数
            cmd = [
                'python',
                self.ai_command,
                '--features', ','.join(map(str, flattened_board))
            ]
            
            # 执行命令
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
                cwd='d:/treaweiqi/myai'  # 在myai目录下执行
            )
            
            # 解析输出
            if result.returncode == 0:
                output = result.stdout.strip()
                lines = output.split('\n')
                
                # 提取预测结果和记录ID
                prediction = None
                record_id = None
                
                for line in lines:
                    if '预测结果：' in line:
                        prediction = int(line.split('：')[1])
                    elif '记录ID：' in line:
                        record_id = line.split('：')[1]
                
                if prediction is not None and record_id is not None:
                    # 将预测结果转换为棋盘坐标
                    x = prediction % board_size
                    y = prediction // board_size
                    
                    # 保存记录ID和预测结果，用于后续反馈
                    self._last_record_id = record_id
                    self._last_prediction = prediction
                    self._last_board_size = board_size
                    print(f"AI{current_player}下在: {x+1}, {y+1}")
                    
                    # 将当前落子添加到历史记录中，初始反馈为0
                    self.history.append((x, y, 0))
                    # 如果历史记录超过最大长度，删除最旧的记录
                    if len(self.history) > self.max_history_length:
                        self.history.pop(0)
                    
                    return (x, y)
                else:
                    print(f"AI返回的输出格式不正确: {output}")
                    return self._get_random_move(board_state)
            else:
                print(f"myai脚本执行失败: {result.stderr}")
                return self._get_random_move(board_state)
                
        except Exception as e:
            print(f"调用myai失败: {e}")
            return self._get_random_move(board_state)
    
    def _count_liberties(self, board_state, group):
        """
        计算棋子组的具体气数
        
        参数:
            board_state: 棋盘状态
            group: 棋子组位置列表
            
        返回:
            int: 气数
        """
        liberties = set()
        board_size = len(board_state)
        
        for x, y in group:
            # 检查四个方向
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < board_size and 0 <= ny < board_size:
                    if board_state[ny][nx] == -1:  # 空位置
                        liberties.add((nx, ny))
        
        return len(liberties)
    
    def calculate_feedback_score(self,killenemy, board_statenum, board_state, current_player):
        """
        计算反馈评分
        
        参数:
            board_state: 当前棋盘状态
            current_player: 当前玩家
            
        返回:
            int: 反馈评分
        """
        # 玩家颜色到编号的映射
        player_map = {'black': 0, 'white': 1, 'red': 2, 'blue': 3}
        current_player_num = player_map.get(current_player, 0)        
        killnum = killenemy
        # 更新分析器的棋盘状态
        self.analyzer.updatenew(board_statenum, board_state, current_player, current_player_num)
        
        # 统计己方和敌方棋子组的气数情况
        board_size = len(board_statenum)
        visited = set()
        own_stones = 0  # 己方存活棋子总数
        
        # 初始化评分
        score = 0
        
        # 遍历棋盘，计算各种指标
        for y in range(board_size):
            for x in range(board_size):
                stone = board_statenum[y][x]
                if stone >= 0 and (x, y) not in visited:
                    # 使用分析器获取相连的棋子组
                    group = self.analyzer.get_group(x, y)
                    for pos in group:
                        visited.add(pos)
                    
                    # 统计己方存活棋子总数
                    if stone == current_player_num:
                        own_stones += len(group)
                    
                    # 计算棋子组的气数
                    liberties = self._count_liberties(board_statenum, group)
                    group_size = len(group) * self.group_size_weight
                    
                    if stone == current_player_num:
                        # 己方棋子组
                        if liberties == 1:
                            # 己方一口气的棋子组：棋子数 * 权重
                            score += group_size * self.liberty1_weight
                        elif liberties == 2:
                            # 己方两口气的棋子组：棋子数 * 权重
                            score += group_size * self.liberty2_weight
                    else:
                        # 敌方棋子组
                        if liberties == 1:
                            # 敌方一口气的棋子组：棋子数 * 权重
                            score += group_size * self.enemy_liberty1_weight
                        elif liberties == 2:
                            # 敌方两口气的棋子组：棋子数 * 权重
                            score += group_size * self.enemy_liberty2_weight
        
        # 加上己方存活棋子总数的评分
        score += own_stones * self.survival_weight
                
        # 加上吃子评分
        score += killnum * self.capture_weight
                
        return score
    
    def _provide_feedback(self, record_id, feedback_score):
        """
        调用provide_feedback.py脚本，提供反馈评分
        
        参数:
            record_id: 预测记录ID
            feedback_score: 反馈评分
        """
        import subprocess
        
        # 检查record_id是否为None，如果是则不提交反馈
        if record_id is None:
            print(f"无法提交反馈: record_id为None，评分: {feedback_score}")
            return
            
        try:
            # 构建命令和参数
            cmd = [
                'python',
                'provide_feedback.py',
                '--record_id', record_id,
                '--feedback', str(feedback_score)
            ]
            
            # 执行命令
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
                cwd='d:/treaweiqi/myai'  # 在myai目录下执行
            )
            
            if result.returncode == 0:
                print(f"反馈已成功提交: {record_id}, 评分: {feedback_score}")
                
                # 将反馈结果更新到历史记录中
                # 假设最新的落子记录是历史记录中的最后一条
                if self.history:
                    # 获取最新的落子记录
                    x, y, _ = self.history[-1]
                    # 更新反馈结果
                    self.history[-1] = (x, y, feedback_score)
            else:
                print(f"提交反馈失败: {result.stderr}")
                
        except Exception as e:
            print(f"调用provide_feedback.py失败: {e}")
