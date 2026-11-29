"""Compatibility entry for preprocessing.extract_frames_grayscale."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "preprocessing.extract_frames_grayscale")
