import time


time_start = time.time()

for i in range(100000):
    print(i)
time_end = time.time()

print(f"total time  {time_end - time_start:.2f} seconds")
