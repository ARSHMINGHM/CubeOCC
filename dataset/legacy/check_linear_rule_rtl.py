"""Compatibility entry for rtl_validation.check_linear_rule_rtl."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "rtl_validation.check_linear_rule_rtl")
