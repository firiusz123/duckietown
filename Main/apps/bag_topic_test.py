#!/usr/bin/env python3
import rosbag

# --- CONFIG ---
bag_path = "cv2_method.bag"   # change to your bag file

def list_topics(bag_path):
    with rosbag.Bag(bag_path, "r") as bag:
        info = bag.get_type_and_topic_info()
        print(f"Topics in {bag_path}:")
        for topic, topic_info in info.topics.items():
            print(f"  {topic} ({topic_info.msg_type}) - {topic_info.message_count} msgs")

if __name__ == "__main__":
    list_topics(bag_path)

