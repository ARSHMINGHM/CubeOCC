"""Compatibility entry for preprocessing.roi_start_detector_model."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "preprocessing.roi_start_detector_model")
