# examples/run_basic.py
import sys
import os
# 将项目根目录添加到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.lh2_sim.core.solver import Simulator

if __name__ == "__main__":
    sim = Simulator()
    sim.run(total_time=10.0, dt=0.5)