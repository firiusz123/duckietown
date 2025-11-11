#!/usr/bin/env python3
"""
Binary Mask Node - Applies HSV color thresholding to camera images.

This node processes camera images to create binary masks based on HSV color ranges,
useful for detecting colored lines and objects in the scene.
"""

import rospy
import cv2
import numpy as np
from cv_bridge import CvBridge, CvBridgeError

# import DTROS-related classes
from duckietown.dtros import DTROS, DTParam, NodeType, ParamType

# import messages
from sensor_msgs.msg import CompressedImage


class BinmaskNode(DTROS):
    """
    Creates binary masks from camera images based on HSV color thresholding.
    
    Subscribes to:
        ~image/in/compressed (CompressedImage): Input camera image
        
    Publishes:
        ~image/mask/compressed (CompressedImage): Binary masked image
        ~image/mask/hsv/compressed (CompressedImage): HSV color space image
        ~image/out/compressed (CompressedImage): Debug output image
    """

    def __init__(self, node_name):
        """Initialize the Binmask Node."""
        super(BinmaskNode, self).__init__(
            node_name=node_name,
            node_type=NodeType.PERCEPTION
        )
        
        # Load parameters
        self._load_parameters()
        
        # Initialize CV bridge
        self._cv_bridge = CvBridge()
        
        # Setup publishers
        self._pub_mask = rospy.Publisher(
            '~image/mask/compressed',
            CompressedImage,
            queue_size=1
        )
        self._pub_hsv = rospy.Publisher(
            '~image/mask/hsv/compressed', 
            CompressedImage,
            queue_size=1
        )
        self._pub_debug_img = rospy.Publisher(
            '~image/out/compressed', 
            CompressedImage, 
            queue_size=1
        )

        # Setup subscribers
        self._sub_image = rospy.Subscriber(
            '~image/in/compressed', 
            CompressedImage, 
            self._cb_image, 
            queue_size=1
        )

        rospy.loginfo(f"[{self.node_name}] Initialized")

    def _load_parameters(self):
        """Load all node parameters."""
        # Read color mask parameters
        color_param = DTParam('~color', param_type=ParamType.DICT)
        self._color_line_mask = {
            k: np.array(v) for k, v in color_param.value.items()
        }

        # Camera parameters
        image_param = DTParam('~image_param', param_type=ParamType.DICT)
        self._img_height = image_param.value['height']
        self._img_width = image_param.value['width']

        # Search area parameters
        search_area_param = DTParam('~search_area', param_type=ParamType.DICT)
        self._search_area = search_area_param.value

        # Normalization factor
        self._normalize_factor = float(1.0 / (self._img_width / 2.0))

    def _cb_image(self, msg):
        """
        Process incoming camera image to create binary mask.
        
        Args:
            msg: CompressedImage message
        """
        try:
            # Convert compressed image to cv2
            image = self._cv_bridge.compressed_imgmsg_to_cv2(msg)
            
            # Apply blur to reduce noise
            image = cv2.blur(image, (5, 5))
            
            # Convert to HSV color space
            image_hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            
            # Publish HSV image for debugging
            hsv_msg = self._cv_bridge.cv2_to_compressed_imgmsg(image_hsv, 'jpg')
            hsv_msg.header.stamp = rospy.Time.now()
            self._pub_hsv.publish(hsv_msg)
            
            # Apply color masks
            lower_mask = cv2.inRange(
                image_hsv,
                self._color_line_mask['lower1'], 
                self._color_line_mask['upper1']
            )
            upper_mask = cv2.inRange(
                image_hsv, 
                self._color_line_mask['lower2'], 
                self._color_line_mask['upper2']
            )

            # Combine masks
            full_mask = cv2.bitwise_or(lower_mask, upper_mask)

            # Apply mask to image
            result_mask = cv2.bitwise_and(image, image, mask=full_mask)

            # Publish masked image
            mask_msg = self._cv_bridge.cv2_to_compressed_imgmsg(result_mask, 'jpg')
            mask_msg.header.stamp = rospy.Time.now()
            self._pub_mask.publish(mask_msg)
            
            # Publish debug image (original with blur)
            debug_msg = self._cv_bridge.cv2_to_compressed_imgmsg(image, 'jpg')
            debug_msg.header.stamp = rospy.Time.now()
            self._pub_debug_img.publish(debug_msg)

        except CvBridgeError as e:
            rospy.logerr(f"[{self.node_name}] CvBridge Error: {e}")


if __name__ == '__main__':
    # Initialize the node
    node = BinmaskNode(node_name='binmask_node')
    
    # Keep it spinning
    rospy.spin()
