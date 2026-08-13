# src/lh2_sim/core/utils.py
import CoolProp.CoolProp as CP

def get_h2_prop(prop: str, T: float, P: float) -> float:
    """
    查询液氢/氢气的热力学属性（封装 CoolProp）
    
    参数:
        prop: 属性类型，如 'D'（密度）, 'H'（比焓）, 'S'（比熵）
        T: 温度 [K]
        P: 压力 [Pa]
    
    返回:
        对应的属性值（单位取决于 prop，如 D 返回 kg/m³）
    """
    try:
        # CoolProp 的 PropsSI 格式：PropsSI(输出参数, 输入参数1名, 输入参数1值, 输入参数2名, 输入参数2值, 流体名称)
        return CP.PropsSI(prop, 'T', T, 'P', P, 'Hydrogen')
    except ValueError as e:
        raise ValueError(f"物性查询失败: T={T}K, P={P}Pa. 错误信息: {e}")

def get_saturation_T(P: float) -> float:
    """根据压力查询饱和温度（用于液氢储罐）"""
    return CP.PropsSI('T', 'P', P, 'Q', 0.0, 'Hydrogen')  # Q=0 表示饱和液态

def get_enthalpy_vaporization(T: float) -> float:
    """查询汽化潜热 [J/kg]（饱和液态 → 饱和气态）"""
    h_l = CP.PropsSI('H', 'T', T, 'Q', 0.0, 'Hydrogen')  # 饱和液比焓
    h_v = CP.PropsSI('H', 'T', T, 'Q', 1.0, 'Hydrogen')  # 饱和气比焓
    return h_v - h_l


# ---------- M3 新增函数 ----------
def get_saturated_vapor_density(T: float) -> float:
    """查询饱和气态密度（Q=1，即纯蒸气）"""
    return CP.PropsSI('D', 'T', T, 'Q', 1.0, 'Hydrogen')

def get_saturated_liquid_density(T: float) -> float:
    """查询饱和液态密度（Q=0）"""
    return CP.PropsSI('D', 'T', T, 'Q', 0.0, 'Hydrogen')

def get_p_from_vapor_density(rho_v: float) -> float:
    """
    根据饱和蒸气密度反推压力（核心！）
    （这里猜测可能用了饱和均质模型，所以要用蒸汽密度反推压力，得到蒸发后的升压结果）
    原理：饱和状态下，蒸气密度和压力一一对应
    """
    return CP.PropsSI('P', 'D', rho_v, 'Q', 1.0, 'Hydrogen')