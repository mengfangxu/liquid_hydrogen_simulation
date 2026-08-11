# src/lh2_sim/core/state.py
class SystemState:
    """系统状态容器（M1阶段仅包含时间和压力）"""
    def __init__(self):
        self.time = 0.0          # 仿真时间 [s]
        self.pressure = 1.0e5    # 压力 [Pa] 初始1bar
    
    def __repr__(self):
        return f"SystemState(time={self.time:.2f}s, pressure={self.pressure/1e5:.2f}bar)"

    
    