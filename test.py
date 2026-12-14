import time
import torch

N = 10_000_0
a = torch.randn(N)
b = torch.randn(N)

start_time = time.time()

c_loop = torch.zeros(N)
for i in range(N):
    c_loop[i] = a[i] * b[i]

time_loop = time.time() - start_time
print(f"Thời gian dùng vòng lặp for: {time_loop:.4f} giây")

# --------------------------------------------------
# CÁCH 2: Dùng Vector hóa (Tính toán ma trận song song)
# --------------------------------------------------
start_time = time.time()

c_vector = a * b  # PyTorch tự nhân tất cả cùng lúc ở tầng C++

time_vector = time.time() - start_time
print(f"Thời gian dùng Vector hóa:  {time_vector:.4f} giây")


print(f"\n=> Vector hóa nhanh hơn khoảng: {time_loop / time_vector:.1f} lần!")
