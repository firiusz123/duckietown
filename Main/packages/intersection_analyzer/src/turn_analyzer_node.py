#!/usr/bin/env python3
"""
Turn Analyzer Node - Analyzes intersection options based on colored line detection.

This node processes camera images to detect colored lines in different areas of the image
(forward, left, right) to determine available turning options at intersections.
"""

import rospy
import cv2
import numpy as np
from cv_bridge import CvBridge, CvBridgeError

# import DTROS-related classes
from duckietown.dtros import DTROS, DTParam, NodeType, ParamType

# import messages
from sensor_msgs.msg import CompressedImage
from std_msgs.msg import Int32
from duckietown_msgs.msg import Twist2DStamped


class TurnAnalyzerNode(DTROS):
    """
    Analyzes turn options at intersections by detecting colored lines in different image regions.
    
    Subscribes to:
        ~image/in/compressed (CompressedImage): Input camera image
        ~spinme (Twist2DStamped): Test callback for turning commands
        
    Publishes:
        ~image/out/compressed (CompressedImage): Debug visualization with search areas
        ~options (Int32): Binary encoded turn options (bit 0=forward, bit 1=left, bit 2=right)
    """

    def __init__(self, node_name):
        """Initialize the Turn Analyzer Node."""
        super(TurnAnalyzerNode, self).__init__(
            node_name=node_name,
            node_type=NodeType.PERCEPTION
        )

        # Load parameters
        self._load_parameters()
        
        # Initialize CV bridge
        self._cv_bridge = CvBridge()
        
        # Setup publishers
        self._pub_debug_img = rospy.Publisher(
            '~image/out/compressed', 
            CompressedImage, 
            queue_size=1
        )
        self._pub_turn_options = rospy.Publisher(
            '~options', 
            Int32, 
            queue_size=1
        )
        
        # Setup subscribers
        self._sub_image = rospy.Subscriber(
            '~image/in/compressed', 
            CompressedImage, 
            self._cb_image, 
            queue_size=1
        )
        self._sub_test = rospy.Subscriber(
            '~spinme', 
            Twist2DStamped, 
            self._cb_test,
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
        self._forward_search = search_area_param.value['forward_search_area']
        self._left_search = search_area_param.value['left_search_area']
        self._right_search = search_area_param.value['right_search_area']

    def _apply_threshold(self, cropped_img, threshold):
        """
        Apply HSV color threshold to detect colored lines.
        
        Args:
            cropped_img: BGR image crop to analyze
            threshold: Minimum number of non-zero pixels to detect a line
            
        Returns:
            1 if line detected (non-zero pixels > threshold), 0 otherwise
        """
        # Convert to HSV color space
        image_hsv = cv2.cvtColor(cropped_img, cv2.COLOR_BGR2HSV)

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
        non_zero_pixels = cv2.countNonZero(full_mask)

        return 1 if non_zero_pixels > threshold else 0

    def _check_forward(self, image):
        """Check for line in forward search area."""
        cropped_img = image[
            self._forward_search['top']:self._forward_search['bottom'], 
            :
        ]
        return self._apply_threshold(cropped_img, self._forward_search['threshold'])

    def _check_left(self, image):
        """Check for line in left search area."""
        cropped_img = image[
            self._left_search['top']:self._left_search['bottom'], 
            self._left_search['left']:self._left_search['right']
        ]
        return self._apply_threshold(cropped_img, self._left_search['threshold'])

    def _check_right(self, image):
        """Check for line in right search area."""
        cropped_img = image[
            self._right_search['top']:self._right_search['bottom'], 
            self._right_search['left']:self._right_search['right']
        ]
        return self._apply_threshold(cropped_img, self._right_search['threshold'])

    def _draw_search_areas(self, image):
        """
        Draw search area boundaries on image for visualization.
        
        Args:
            image: Image to draw on (modified in place)
        """
        # Draw forward search area boundaries (green)
        cv2.line(
            image, 
            (0, self._forward_search['top']), 
            (self._img_width, self._forward_search['top']), 
            (0, 255, 0), 
            2
        )
        cv2.line(
            image, 
            (0, self._forward_search['bottom']), 
            (self._img_width, self._forward_search['bottom']), 
            (0, 255, 0), 
            2
        )

        # Draw left search area boundaries (blue)
        cv2.line(
            image, 
            (self._left_search['right'], self._left_search['top']), 
            (self._left_search['right'], self._left_search['bottom']), 
            (255, 0, 0), 
            2
        )

        # Draw right search area boundaries (blue)
        cv2.line(
            image, 
            (self._right_search['left'], self._right_search['top']), 
            (self._right_search['left'], self._right_search['bottom']), 
            (255, 0, 0), 
            2
        )

    def _cb_test(self, msg):
        """Test callback for debugging turn commands."""
        rospy.loginfo(f"[{self.node_name}] Received turn command: {msg.data}")

    def _cb_image(self, msg):
        """
        Process incoming camera image to detect turn options.
        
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
            result_image = cv2.bitwise_and(image, image, mask=full_mask)
            
            # Draw search area boundaries for visualization
            self._draw_search_areas(result_image)
            
            # Publish debug image
            debug_msg = self._cv_bridge.cv2_to_compressed_imgmsg(
                result_image, 
                'jpg'
            )
            debug_msg.header.stamp = rospy.Time.now()
            self._pub_debug_img.publish(debug_msg)
            
            # Check each direction for line detection
            forward_detected = self._check_forward(result_image)
            left_detected = self._check_left(result_image)
            right_detected = self._check_right(result_image)
            
            # Encode turn options as binary (bit 0=forward, bit 1=left, bit 2=right)
            turn_options = (
                forward_detected * (2**0) + 
                left_detected * (2**1) + 
                right_detected * (2**2)
            )
            
            # Publish turn options
            self._pub_turn_options.publish(turn_options)

        except CvBridgeError as e:
            rospy.logerr(f"[{self.node_name}] CvBridge Error: {e}")


if __name__ == '__main__':
    # Initialize the node
    node = TurnAnalyzerNode(node_name='turn_analyzer_node')
    
    # Keep it spinning
    rospy.spin()
