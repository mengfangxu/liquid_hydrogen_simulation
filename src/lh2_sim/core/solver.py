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
# from src.lh2_sim.core.state import SystemState
# from src.lh2_sim.core import utils  # 导入工具模块

# class Simulator:
#     def __init__(self):
#         self.state = SystemState()
#         self.running = True
    
#     def initialize(self):
#         """仿真初始化：计算初始物性"""
#         print("正在初始化物性...")
#         self.state.update_properties(utils)
#         print(f"初始状态: {self.state}")
#         print("仿真初始化完成。")
    
#     def step(self, dt: float):
#         """推进一个时间步长（M2 阶段仍只更新时钟）"""
#         self.state.time += dt
#         # 注意：M3 阶段会在这里调用 self.state.update_properties(utils) 来更新压力
#         # 现在先保持简单，只打印时间
#         print(f"推进时间步: t = {self.state.time:.3f}s")
#         return True
    
#     def run(self, total_time: float, dt: float = 0.1):
#         self.initialize()
#         steps = int(total_time / dt)
#         for i in range(steps):
#             if not self.step(dt):
#                 print("仿真异常终止。")
#                 break
#         print("仿真结束。")









#############M3版本########
        # src/lh2_sim/core/solver.py
import yaml
import os
from src.lh2_sim.core.state import SystemState
from src.lh2_sim.core import utils

class Simulator:
    def __init__(self, config_path: str = None):
        self.state = SystemState()
        self.Q_leak = 10.0      # 默认漏热 [W]
        self.dt = 1.0           # 默认步长 [s]
        
        # 如果传入了配置文件，则加载
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                
                # 读取储罐参数
                tank = config['tank']
                self.state.tank_volume = tank['volume']
                self.state.liquid_volume = tank['initial_liquid_volume']
                self.state.pressure = tank['initial_pressure']
                self.state.temperature = tank['initial_temperature']
                
                # 读取漏热
                self.Q_leak = config['heat_leak']
                # 读取电功率
                self.Q_heater = config['heater_power']
                
                # 读取步长
                self.dt = config['simulation']['dt']
    
    def initialize(self):
        """仿真启动：计算初始质量"""
        self.state.initialize(utils)
        print(f"初始状态: {self.state}")
    
    def step(self, dt: float) -> bool:
        """
        单步推进：施加漏热与其他热源，更新压力和温度
        """
        # 计算总热功率：漏热 + 电加热
        total_power = self.Q_leak + self.Q_heater
        
        # 调用状态的热力学更新
        self.state.apply_heat_leak(dt, total_power, utils)
        
        # 更新时间
        self.state.time += dt
        
        # 每10秒打印一次进度（避免刷屏）
        if abs(self.state.time % 10) < 1e-6 or int(self.state.time) % 10 == 0:
            print(f"进度: t={self.state.time:.1f}s, P={self.state.pressure/1e5:.2f}bar")
        
        return True
    
    def run(self, total_time: float):
        """运行总时长为 total_time 的仿真"""
        self.initialize()
        steps = int(total_time / self.dt)
        for i in range(steps):
            if not self.step(self.dt):
                break
        print("仿真结束。")