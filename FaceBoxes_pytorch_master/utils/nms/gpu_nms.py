# --------------------------------------------------------
# Fast R-CNN
# Copyright (c) 2015 Microsoft
# Licensed under The MIT License [see LICENSE for details]
# Written by Ross Girshick
# --------------------------------------------------------


def gpu_nms(dets, thresh, device_id=0):
    """GPU NMS stub - not available on CPU build."""
    raise NotImplementedError("GPU NMS is not available. Use force_cpu=True.")
