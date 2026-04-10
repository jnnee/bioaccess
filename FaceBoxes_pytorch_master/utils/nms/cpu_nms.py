# --------------------------------------------------------
# Fast R-CNN
# Copyright (c) 2015 Microsoft
# Licensed under The MIT License [see LICENSE for details]
# Written by Ross Girshick
# --------------------------------------------------------

import numpy as np
from .py_cpu_nms import py_cpu_nms


def cpu_nms(dets, thresh):
    """Pure Python NMS baseline."""
    return py_cpu_nms(dets, thresh)


def cpu_soft_nms(dets, thresh, method=0):
    """Soft NMS baseline."""
    return py_cpu_nms(dets, thresh)
