"""Compatibility entry for rtl_validation.run_grayscale_grid_rtl_sim."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "rtl_validation.run_grayscale_grid_rtl_sim")
