#!/usr/bin/env python3
import rosbag
import matplotlib.pyplot as plt
import numpy as np

# --- CONFIG ---
bag1_path = "cv2_method.bag"
bag2_path = "slicing_method.bag"
topic_name = "/d1/centroid_node/image/centroids/time_characteristics"

def load_bag_data(bag_path, topic):
    values = []
    with rosbag.Bag(bag_path, "r") as bag:
        for _, msg, _ in bag.read_messages(topics=[topic]):
            values.append(msg.data)  # Float32 value
    return np.array(values)

# Load both bags
v1 = load_bag_data(bag1_path, topic_name)
v2 = load_bag_data(bag2_path, topic_name)

# Make sure both arrays are the same length for subtraction
min_len = min(len(v1), len(v2))
v1 = v1[:min_len]
v2 = v2[:min_len]
x = np.arange(1, min_len + 1)  # integer x-axis

# Plot
plt.figure(figsize=(10,6))

plt.subplot(3,1,1)
plt.plot(x, v1, label="Algorithm 1", color="blue")
plt.ylabel("Time [s]")
plt.legend()
plt.grid(True)

plt.subplot(3,1,2)
plt.plot(x, v2, label="Algorithm 2", color="green")
plt.ylabel("Time [s]")
plt.legend()
plt.grid(True)

plt.subplot(3,1,3)
plt.plot(x, v1 - v2, label="Difference", color="red")
plt.xlabel("Loop iteration")
plt.ylabel("Time difference [s]")
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.show()
