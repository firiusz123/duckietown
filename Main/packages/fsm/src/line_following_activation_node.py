#!/usr/bin/env python3
"""
Line Following Activation Node - Distance-based activation for line following.

This node extends DistanceActivationNode to provide activation signals
specifically for the line following subsystem.
"""

from distance_activation_node import DistanceActivationNode
import rospy


class LineFollowingActivationNode(DistanceActivationNode):
    """
    Line following activation based on distance thresholds.
    
    Inherits all functionality from DistanceActivationNode.
    """
    
    def __init__(self, node_name):
        """Initialize the Line Following Activation Node."""
        super(LineFollowingActivationNode, self).__init__(node_name)


if __name__ == "__main__":
    # Initialize the node
    rospy.init_node("line_following_activation_node", anonymous=False)
    
    # Create node instance
    node = LineFollowingActivationNode("line_following_activation_node")
    
    # Keep it spinning
    rospy.spin()
