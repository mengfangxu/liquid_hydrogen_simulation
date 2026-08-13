# examples/run_basic.py
# import sys
# import os
# # 将项目根目录添加到Python路径
# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# from src.lh2_sim.core.solver import Simulator

# if __name__ == "__main__":
#     sim = Simulator()
#     sim.run(total_time=10.0, dt=0.5)



#########M2版本###########
# examples/run_basic.py
# import sys
# import os
# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# from src.lh2_sim.core.solver import Simulator
# from src.lh2_sim.core import utils  # 导入工具模块，单独测试物性

# if __name__ == "__main__":
#     # ----- 测试1：单独验证物性库是否正常 -----
#     print("="*40)
#     print("M2 物性验证测试")
#     print("="*40)
    
#     # 液氢常压沸点约 20.28K，查询密度
#     T_test = 20.28  # K
#     P_test = 101325  # Pa (1 atm)
    
#     rho_liquid = utils.get_h2_prop('D', T_test, P_test)
#     print(f"液氢在 {T_test:.2f}K, {P_test/1000:.1f}kPa 下的密度: {rho_liquid:.2f} kg/m³")
    
#     # 验证饱和温度（看看 1atm 下沸点是不是 20.28K）
#     T_sat = utils.get_saturation_T(P_test)
#     print(f"1atm 下液氢饱和温度: {T_sat:.3f}K")
    
#     print("\n" + "="*40)
#     print("开始运行完整仿真")
#     print("="*40)
    
#     # ----- 测试2：运行仿真引擎（验证 state 初始化） -----
#     sim = Simulator()
#     sim.run(total_time=2.0, dt=0.5)  # 只跑 2 秒，便于观察输出




#########M3版本###########
    # examples/run_basic.py
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.lh2_sim.core.solver import Simulator

if __name__ == "__main__":
    # 定位配置文件
    config_path = os.path.join(os.path.dirname(__file__), '..', 
                               'data', 'initial_conditions', 'tank_config.yaml')
    
    # 检查配置文件是否存在
    if not os.path.exists(config_path):
        print(f"错误: 配置文件未找到 -> {config_path}")
        sys.exit(1)
    
    # 创建仿真器并运行（模拟1小时）
    sim = Simulator(config_path)
    sim.run(total_time=3600.0)  # 3600秒 = 1小时