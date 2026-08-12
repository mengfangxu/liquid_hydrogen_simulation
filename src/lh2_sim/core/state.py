# src/lh2_sim/core/state.py
# class SystemState:
#     """系统状态容器（M1阶段仅包含时间和压力）"""
#     def __init__(self):
#         self.time = 0.0          # 仿真时间 [s]
#         self.pressure = 1.0e5    # 压力 [Pa] 初始1bar
    
#     def __repr__(self):
#         return f"SystemState(time={self.time:.2f}s, pressure={self.pressure/1e5:.2f}bar)"

    
########M2版本########
# src/lh2_sim/core/state.py
import numpy as np

class SystemState:
    """
    系统状态容器（M2 升级版）
    包含时间、压力、温度、液位及质量
    """
    def __init__(self):
        # ---------- 基础时变参数 ----------
        self.time = 0.0              # 仿真时间 [s]
        self.pressure = 1.0e5        # 罐内压力 [Pa] (1 bar)
        self.temperature = 20.0      # 罐内温度 [K] (液氢常压沸点约 20.3K)
        
        # ---------- 储罐几何参数（硬编码默认值，后续会移到配置文件） ----------
        self.tank_volume = 10.0      # 储罐总体积 [m³]
        self.liquid_volume = 8.0     # 当前液相体积 [m³] （假设初始充注率 80%）
        
        # ---------- 质量参数（M2 阶段先赋占位符，后面由初始化函数计算） ----------
        self.mass_liquid = 0.0       # 液相质量 [kg]
        self.mass_vapor = 0.0        # 气相质量 [kg]
        self.mass_total = 0.0        # 总质量 [kg]
        
        # ---------- 物性缓存（用于加速，避免重复查询） ----------
        self.density_liquid = 0.0    # 液相密度 [kg/m³]
        self.density_vapor = 0.0     # 气相密度 [kg/m³]
        
    def update_properties(self, utils_module):
        """
        根据当前 P, T 更新所有物性及质量（M2 核心方法）
        参数 utils_module: 传入 utils 模块，用于调用物性函数
        """
        # 1. 查密度
        self.density_liquid = utils_module.get_h2_prop('D', self.temperature, self.pressure)
        # 注意：气相密度需要知道干度，这里简单按饱和气相处理（Q=1）
        # 实际工程中气相通常处于饱和状态，我们暂用饱和气密度近似
        self.density_vapor = utils_module.get_h2_prop('D', self.temperature, self.pressure)
        
        # 2. 计算质量（体积 × 密度）
        # 注意：液相体积不能超过总容积；气相体积 = 总容积 - 液相体积
        vapor_volume = self.tank_volume - self.liquid_volume
        self.mass_liquid = self.liquid_volume * self.density_liquid
        self.mass_vapor = vapor_volume * self.density_vapor
        self.mass_total = self.mass_liquid + self.mass_vapor
        
    def __repr__(self):
        return (f"SystemState(time={self.time:.2f}s, P={self.pressure/1e5:.2f}bar, "
                f"T={self.temperature:.2f}K, liquid_mass={self.mass_liquid:.2f}kg, "
                f"total_mass={self.mass_total:.2f}kg)")