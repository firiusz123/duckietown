#!/usr/bin/env python3
"""
Distance Activation Node - Activates/deactivates based on distance thresholds.

This node monitors distance measurements and triggers activation/deactivation
signals when values cross configured thresholds.
"""

import rospy
from duckietown.dtros import DTROS, DTParam, NodeType, ParamType

# import messages
from std_msgs.msg import Float32
from duckietown_msgs.msg import BoolStamped

class DistanceActivationNode(DTROS):
    """
    Monitors distance and sends activation signals based on thresholds.
    
    Subscribes to:
        ~in (Float32): Distance measurement
        
    Publishes:
        ~activate_acc (BoolStamped): Activation signal
    """

    def __init__(self, node_name):
        """Initialize the Distance Activation Node."""
        super(DistanceActivationNode, self).__init__(
            node_name=node_name,
            node_type=NodeType.PERCEPTION 
        )

        self.node_name = node_name

        # Load threshold parameters
        self._upper_threshold = DTParam(
            f"~{node_name}_upper", 
            param_type=ParamType.FLOAT
        )
        self._lower_threshold = DTParam(
            f"~{node_name}_lower", 
            param_type=ParamType.FLOAT
        )

        # Setup publisher
        self._publisher = rospy.Publisher(
            "~activate_acc", 
            BoolStamped,
            queue_size=1
        )

        # Setup subscriber
        self._subscriber = rospy.Subscriber(
            "~in", 
            Float32, 
            self._cb_distance, 
            queue_size=1
        )

        rospy.loginfo(f"[{self.node_name}] Initialized")

    def _cb_distance(self, msg):
        """
        Process distance measurement and publish activation signal.
        
        Args:
            msg: Float32 distance message
        """
        value = msg.data
        
        # Create activation message
        activation_msg = BoolStamped()
        activation_msg.header.stamp = rospy.Time.now()
        
        # Check if value is within thresholds
        if value > self._upper_threshold.value or value < self._lower_threshold.value:
            activation_msg.data = False
        else:
            activation_msg.data = True
        
        # Publish activation signal
        self._publisher.publish(activation_msg)
