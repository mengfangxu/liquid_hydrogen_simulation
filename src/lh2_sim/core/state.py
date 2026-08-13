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
# import numpy as np

# class SystemState:
#     """
#     系统状态容器（M2 升级版）
#     包含时间、压力、温度、液位及质量
#     """
#     def __init__(self):
#         # ---------- 基础时变参数 ----------
#         self.time = 0.0              # 仿真时间 [s]
#         self.pressure = 1.0e5        # 罐内压力 [Pa] (1 bar)
#         self.temperature = 20.0      # 罐内温度 [K] (液氢常压沸点约 20.3K)
        
#         # ---------- 储罐几何参数（硬编码默认值，后续会移到配置文件） ----------
#         self.tank_volume = 10.0      # 储罐总体积 [m³]
#         self.liquid_volume = 8.0     # 当前液相体积 [m³] （假设初始充注率 80%）
        
#         # ---------- 质量参数（M2 阶段先赋占位符，后面由初始化函数计算） ----------
#         self.mass_liquid = 0.0       # 液相质量 [kg]
#         self.mass_vapor = 0.0        # 气相质量 [kg]
#         self.mass_total = 0.0        # 总质量 [kg]
        
#         # ---------- 物性缓存（用于加速，避免重复查询） ----------
#         self.density_liquid = 0.0    # 液相密度 [kg/m³]
#         self.density_vapor = 0.0     # 气相密度 [kg/m³]
        
#     def update_properties(self, utils_module):
#         """
#         根据当前 P, T 更新所有物性及质量（M2 核心方法）
#         参数 utils_module: 传入 utils 模块，用于调用物性函数
#         """
#         # 1. 查密度
#         self.density_liquid = utils_module.get_h2_prop('D', self.temperature, self.pressure)
#         # 注意：气相密度需要知道干度，这里简单按饱和气相处理（Q=1）
#         # 实际工程中气相通常处于饱和状态，我们暂用饱和气密度近似
#         self.density_vapor = utils_module.get_h2_prop('D', self.temperature, self.pressure)
        
#         # 2. 计算质量（体积 × 密度）
#         # 注意：液相体积不能超过总容积；气相体积 = 总容积 - 液相体积
#         vapor_volume = self.tank_volume - self.liquid_volume
#         self.mass_liquid = self.liquid_volume * self.density_liquid
#         self.mass_vapor = vapor_volume * self.density_vapor
#         self.mass_total = self.mass_liquid + self.mass_vapor
        
#     def __repr__(self):
#         return (f"SystemState(time={self.time:.2f}s, P={self.pressure/1e5:.2f}bar, "
#                 f"T={self.temperature:.2f}K, liquid_mass={self.mass_liquid:.2f}kg, "
#                 f"total_mass={self.mass_total:.2f}kg)")



########M3版本########
# src/lh2_sim/core/state.py
import numpy as np

class SystemState:
    def __init__(self):
        # ---------- 时变参数 ----------
        self.time = 0.0
        self.pressure = 1.0e5          # [Pa]
        self.temperature = 20.0        # [K]
        
        # ---------- 储罐几何（初始值，后续由配置文件覆盖） ----------
        self.tank_volume = 10.0        # [m³]
        self.liquid_volume = 8.0       # [m³]
        
        # ---------- 质量（占位，由 initialize 填充） ----------
        self.mass_liquid = 0.0
        self.mass_vapor = 0.0
        self.mass_total = 0.0
        
    def initialize(self, utils):
        """
        M3 初始化：使用真实的饱和气密度计算初始质量
        """
        # 1. 查询密度（液相用原来的，气相用新函数）
        rho_l = utils.get_saturated_liquid_density(self.temperature)
        rho_v = utils.get_saturated_vapor_density(self.temperature)  # 修正！
        
        # 2. 计算质量
        vapor_volume = self.tank_volume - self.liquid_volume
        self.mass_liquid = self.liquid_volume * rho_l
        self.mass_vapor = vapor_volume * rho_v
        self.mass_total = self.mass_liquid + self.mass_vapor
        
        print(f"初始化: 液相={self.mass_liquid:.2f}kg, 气相={self.mass_vapor:.2f}kg")
        
    def apply_heat_leak(self, dt: float, Q_in: float, utils):
        """
        核心方法：在一个时间步内，将漏热转化为蒸发，更新压力
        """
        # 1. 如果液体已经蒸发完，停止计算
        if self.mass_liquid <= 0:
            return
            
        # 2. 获取当前物性（注意：温度和压力是饱和对应的）
        rho_l = utils.get_saturated_liquid_density(self.temperature)
        h_fg = utils.get_enthalpy_vaporization(self.temperature)
        
        # 3. 计算本步蒸发的质量（能量守恒）
        dm = (Q_in * dt) / h_fg
        
        # 4. 防止蒸发量超过剩余液体（数值保护）
        if dm > self.mass_liquid:
            dm = self.mass_liquid
        
        # 5. 更新质量
        self.mass_liquid -= dm
        self.mass_vapor += dm
        
        # 6. 更新液相体积
        dV_l = -dm / rho_l
        self.liquid_volume += dV_l
        
        # 7. 计算气相体积
        vapor_volume = self.tank_volume - self.liquid_volume
        if vapor_volume > 0:
            # 8. 计算实际气相密度
            rho_v_actual = self.mass_vapor / vapor_volume
            
            # 9. 核心反推：根据蒸气密度求出压力
            self.pressure = utils.get_p_from_vapor_density(rho_v_actual)
            
            # 10. 更新温度（饱和状态下，温度随压力变化）
            self.temperature = utils.get_saturation_T(self.pressure)
        
        # 11. 更新总质量
        self.mass_total = self.mass_liquid + self.mass_vapor
        
    def __repr__(self):
        return (f"t={self.time:.1f}s, P={self.pressure/1e5:.2f}bar, "
                f"液氢={self.mass_liquid:.1f}kg, 氢气={self.mass_vapor:.1f}kg")