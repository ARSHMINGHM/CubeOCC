"""Fail-closed tests for reference association and RGB metadata boundaries."""
import unittest

from labeling.label_rgb_pilot import bit_roles, pack_bits, review_records, score_candidate, select_exact_candidate


class ReferenceTests(unittest.TestCase):
    def test_filename_order_does_not_assign_optical_order(self):
        observed = [{'filename':'Screenshot.jpg','type':'DATA','cells':'2'*64},
                    {'filename':'frame_04.jpg','type':'DATA','cells':'1'*64}]
        reference = [{'index':1,'type':'DATA','cells':'1'*64},
                     {'index':2,'type':'DATA','cells':'2'*64}]
        score = score_candidate(observed,reference)
        self.assertEqual(score['symbol_differences'],0)
        self.assertEqual({m['filename']:m['reference_index'] for m in score['matches']},
                         {'Screenshot.jpg':2,'frame_04.jpg':1})

    def test_one_reference_frame_cannot_explain_two_captures(self):
        observed = [{'filename':str(i),'type':'DATA','cells':'1'*64} for i in range(2)]
        reference = [{'index':1,'type':'DATA','cells':'1'*64},
                     {'index':2,'type':'DATA','cells':'2'*64}]
        self.assertEqual(score_candidate(observed,reference)['symbol_differences'],64)

    def test_ambiguous_and_inexact_references_are_rejected(self):
        for candidates in ([{'symbol_differences':1}],
                           [{'symbol_differences':0},{'symbol_differences':0}]):
            with self.assertRaises(ValueError):select_exact_candidate(candidates)

    def test_visual_annotation_must_be_valid_eight_by_eight(self):
        with self.assertRaises(ValueError):
            review_records({'frames':{'x':{'visual_role':'DATA','rows':['8'*8]*8}}})

    def test_sequence_boundary_can_cross_one_RGB_cell(self):
        positions=[i for i in range(64) if i not in (0,1,7,56,63)]
        metadata={'corner_markers':[{'row':0,'col':0},{'row':0,'col':7},{'row':7,'col':0},{'row':7,'col':7}],
            'clk_cell':{'row':0,'col':1},'payload_cells':[{'row':i//8,'col':i%8} for i in positions],
            'metadata_bits_per_data_frame':8}
        frame={'type':'DATA','valid_payload_bits':101}
        self.assertEqual(bit_roles(frame,4,metadata),['sequence','sequence','bitstream'])
        roles=[role for cell in positions for role in bit_roles(frame,cell,metadata)]
        self.assertEqual(roles.count('sequence'),8)
        self.assertEqual(roles.count('bitstream'),101)
        self.assertEqual(roles.count('padding'),68)

    def test_non_byte_aligned_coded_bits_keep_zero_file_padding(self):
        self.assertEqual(pack_bits([1,0,1]),b'\xa0')
        self.assertEqual(pack_bits([]),b'')


if __name__=='__main__':unittest.main()
