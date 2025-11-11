#!/usr/bin/env python3
"""
Centroid Node - Detects centroids of colored regions in binary masked images.

This node processes binary masked images to find centroids of colored regions,
which can be used for line following and path tracking.
"""

import time
import rospy
import cv2
import numpy as np
from cv_bridge import CvBridge, CvBridgeError

# import DTROS-related classes
from duckietown.dtros import DTROS, DTParam, NodeType, ParamType

# import messages
from sensor_msgs.msg import CompressedImage
from std_msgs.msg import Float32MultiArray, Float32


class CentroidNode(DTROS):
    """
    Detects centroids of colored regions in binary masked images.
    
    Subscribes to:
        ~image/mask/compressed (CompressedImage): Binary masked input image
        
    Publishes:
        ~image/centroids (Float32MultiArray): Detected centroid coordinates
        ~image/centroids/time_characteristics (Float32): Processing time in seconds
    """

    def __init__(self, node_name):
        """Initialize the Centroid Node."""
        super(CentroidNode, self).__init__(
            node_name=node_name,
            node_type=NodeType.PERCEPTION
        )
        
        # Load parameters
        self._load_parameters()
        
        # Initialize CV bridge
        self._cv_bridge = CvBridge()
        
        # Initialize state variables
        self._centers = []
        self._points = []
        
        # Setup publishers
        self._pub_centroid = rospy.Publisher(
            '~image/centroids', 
            Float32MultiArray, 
            queue_size=1
        )
        self._pub_loop_time = rospy.Publisher(
            '~image/centroids/time_characteristics', 
            Float32,
            queue_size=1
        )

        # Setup subscribers
        self._sub_image = rospy.Subscriber(
            '~image/mask/compressed', 
            CompressedImage, 
            self._cb_image, 
            queue_size=1
        )

        rospy.loginfo(f"[{self.node_name}] Initialized with algorithm {self._centroid_algo}")

    def _load_parameters(self):
        """Load all node parameters."""
        # Camera parameters
        image_param = DTParam('~image_param', param_type=ParamType.DICT)
        self._img_height = image_param.value['height']
        self._img_width = image_param.value['width']
        
        # Search area parameters
        search_area_param = DTParam('~search_area', param_type=ParamType.DICT)
        self._search_area = search_area_param.value
        
        # Centroid detection method
        centroid_method = DTParam('~centroid_search_method', param_type=ParamType.DICT).value
        self._centroid_algo = centroid_method['method']
        
        # Algorithm-specific parameters
        if self._centroid_algo == 0:
            self._centroid_lower_threshold = centroid_method['centroid_lower_threshold']
            self._centroid_upper_threshold = centroid_method['centroid_upper_threshold']

    def _chunk_image(self, image):
        """
        Split image into horizontal chunks for processing.
        
        Args:
            image: Input image to chunk
            
        Returns:
            List of image chunks
        """
        chunks = []
        top = self._search_area['top']
        bottom = self._search_area['bottom']
        n = self._search_area['n']
        chunk_height = (bottom - top) // n

        for i in range(n - 1):
            chunk_start = top + i * chunk_height
            chunk_end = top + (i + 1) * chunk_height
            chunks.append(image[chunk_start:chunk_end, 0:self._img_width])
            
        return chunks

    def _calculate_center(self, image):
        """
        Calculate centroid of the largest contour in image.
        
        Args:
            image: Input image
            
        Returns:
            Tuple (cx, cy) or None if no valid contour found
        """
        # Convert to grayscale
        gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply binary threshold
        _, thresh_image = cv2.threshold(gray_image, 127, 255, cv2.THRESH_BINARY)
        
        # Find contours
        contours, _ = cv2.findContours(
            thresh_image, 
            cv2.RETR_EXTERNAL, 
            cv2.CHAIN_APPROX_SIMPLE
        )

        if not contours:
            return None
        
        # Get largest contour
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Calculate moments
        M = cv2.moments(largest_contour)
        
        # Calculate centroid
        if M['m00'] != 0:
            cx = int(M['m10'] / M['m00'])
            cy = int(M['m01'] / M['m00'])
            return (cx, cy)
        
        return None

    def _get_centroids_contour_area(self, image):
        """
        Find centroids using contour area filtering (Algorithm 0).
        
        Args:
            image: Compressed image message
        """
        # Convert image
        img = self._cv_bridge.compressed_imgmsg_to_cv2(image)
        
        # Crop to search width
        width_search = self._search_area['width_search']
        cropped_image = img[:, 0:width_search]
        
        # Convert to grayscale
        gray_image = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2GRAY)

        # Apply binary threshold
        _, thresh_image = cv2.threshold(gray_image, 10, 255, cv2.THRESH_BINARY)
        
        # Find contours
        contours, _ = cv2.findContours(
            image=thresh_image, 
            mode=cv2.RETR_EXTERNAL,
            method=cv2.CHAIN_APPROX_SIMPLE
        )
        
        self._points = []
        for contour in contours:
            M = cv2.moments(contour)
            area = cv2.contourArea(contour)
            
            # Filter by area threshold
            if area > self._centroid_upper_threshold or area < self._centroid_lower_threshold:
                continue

            # Calculate centroid
            if M['m00'] > 10:
                cx = int(M['m10'] / M['m00'])
                cy = int(M['m01'] / M['m00'])
                self._points.append((cx, cy))

    def _get_centroids_chunked(self, image):
        """
        Find centroids using image chunking method (Algorithm 1).
        
        Args:
            image: OpenCV image
        """
        # Chunk image
        chunks = self._chunk_image(image)
        top = self._search_area['top']
        bottom = self._search_area['bottom']
        n = self._search_area['n']
        chunk_height = (bottom - top) // n

        # Calculate center points of each chunk
        centers = []
        for i, chunk in enumerate(chunks):
            center_point = self._calculate_center(chunk)
            if center_point:
                centers.append((center_point[0], center_point[1] + chunk_height * i + top))
            else:
                centers.append(None)
        
        self._points = []
        self._centers = centers

        # Group consecutive valid centers
        counter = 0
        acc_x = 0
        acc_y = 0
        
        for center in centers:
            if center:
                acc_x += center[0]
                acc_y += center[1]
                counter += 1
            else:
                # End of group - calculate average
                if counter > 0:
                    self._points.append((acc_x / counter, acc_y / counter))
                acc_x = 0
                acc_y = 0
                counter = 0
        
        # Handle last group
        if counter > 0:
            self._points.append((acc_x / counter, acc_y / counter))

    def _cb_image(self, msg):
        """
        Process incoming masked image to detect centroids.
        
        Args:
            msg: CompressedImage message
        """
        start_time = time.time()
        
        try:
            if self._centroid_algo == 0:
                # Contour area filtering algorithm
                self._get_centroids_contour_area(msg)
                    
            elif self._centroid_algo == 1:
                # Image chunking algorithm
                image = self._cv_bridge.compressed_imgmsg_to_cv2(msg)
                self._get_centroids_chunked(image)
            
            # Publish centroids if found
            if self._points:
                centroid_msg = Float32MultiArray()
                centroid_msg.data = [
                    coordinate 
                    for point in self._points 
                    for coordinate in point
                ]
                self._pub_centroid.publish(centroid_msg)
            
            # Publish processing time
            elapsed_time = time.time() - start_time
            self._pub_loop_time.publish(elapsed_time)
            
        except CvBridgeError as e:
            rospy.logerr(f"[{self.node_name}] CvBridge Error: {e}")


if __name__ == '__main__':
    # Initialize the node
    node = CentroidNode(node_name='centroid_node')
    
    # Keep it spinning
    rospy.spin()
