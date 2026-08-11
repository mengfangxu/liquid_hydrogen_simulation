# src/lh2_sim/core/solver.py
from .state import SystemState

class Simulator:
    """主仿真引擎"""
    def __init__(self):
        self.state = SystemState()
        self.running = True
    
    def initialize(self):
        """仿真初始化（M1阶段什么都不做）"""
        print("仿真初始化完成。")
    
    def step(self, dt: float):
        """推进一个时间步长"""
        self.state.time += dt
        print(f"推进时间步: t = {self.state.time:.3f}s")
        return True
    
    def run(self, total_time: float, dt: float = 0.1):
        """运行总时长为 total_time 的仿真"""
        self.initialize()
        steps = int(total_time / dt)
        for i in range(steps):
            if not self.step(dt):
                print("仿真异常终止。")
                break
        print("仿真结束。")