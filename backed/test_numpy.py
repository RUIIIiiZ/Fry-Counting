import warnings
# 忽略numpy警告
warnings.filterwarnings("ignore")

import numpy as np

print("Numpy version:", np.__version__)
print("Numpy file:", np.__file__)

# 测试numpy功能
a = np.array([1, 2, 3])
b = np.array([4, 5, 6])
c = a + b
print("Test array addition:", c)