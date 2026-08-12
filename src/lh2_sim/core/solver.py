# src/lh2_sim/core/solver.py
# from .state import SystemState

# class Simulator:
#     """主仿真引擎"""
#     def __init__(self):
#         self.state = SystemState()
#         self.running = True
    
#     def initialize(self):
#         """仿真初始化（M1阶段什么都不做）"""
#         print("仿真初始化完成。")
    
#     def step(self, dt: float):
#         """推进一个时间步长"""
#         self.state.time += dt
#         print(f"推进时间步: t = {self.state.time:.3f}s")
#         return True
    
#     def run(self, total_time: float, dt: float = 0.1):
#         """运行总时长为 total_time 的仿真"""
#         self.initialize()
#         steps = int(total_time / dt)
#         for i in range(steps):
#             if not self.step(dt):
#                 print("仿真异常终止。")
#                 break
#         print("仿真结束。")



#############M2版本########
# src/lh2_sim/core/solver.py
from src.lh2_sim.core.state import SystemState
from src.lh2_sim.core import utils  # 导入工具模块

class Simulator:
    def __init__(self):
        self.state = SystemState()
        self.running = True
    
    def initialize(self):
        """仿真初始化：计算初始物性"""
        print("正在初始化物性...")
        self.state.update_properties(utils)
        print(f"初始状态: {self.state}")
        print("仿真初始化完成。")
    
    def step(self, dt: float):
        """推进一个时间步长（M2 阶段仍只更新时钟）"""
        self.state.time += dt
        # 注意：M3 阶段会在这里调用 self.state.update_properties(utils) 来更新压力
        # 现在先保持简单，只打印时间
        print(f"推进时间步: t = {self.state.time:.3f}s")
        return True
    
    def run(self, total_time: float, dt: float = 0.1):
        self.initialize()
        steps = int(total_time / dt)
        for i in range(steps):
            if not self.step(dt):
                print("仿真异常终止。")
                break
        print("仿真结束。")