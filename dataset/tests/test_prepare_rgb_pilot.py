"""Geometry regressions: independently projected colored grid and missing BR."""
import unittest
import cv2
import numpy as np
from PIL import Image

from preprocessing.prepare_monitor_capture import warp_image
from preprocessing.prepare_rgb_pilot import detect_outer_quad


class GeometryTests(unittest.TestCase):
    quad = np.array([[70, 40], [460, 55], [440, 430], [60, 410]], dtype=np.float32)

    def captured(self, cells):
        board = np.zeros((512, 512, 3), np.uint8)
        for cell, symbol in enumerate(cells):
            row, col = divmod(cell, 8)
            board[row*64:(row+1)*64, col*64:(col+1)*64] = [255 if symbol & bit else 0 for bit in (4, 2, 1)]
        h = cv2.getPerspectiveTransform(np.array([[0, 0], [511, 0], [511, 511], [0, 511]], np.float32), self.quad)
        raster = cv2.warpPerspective(board, h, (520, 470), flags=cv2.INTER_NEAREST)
        # Thin white screen-edge distractors must not enlarge the ROI.
        raster[0:3, 12:90] = 255
        raster[90:180, -3:] = 255
        return Image.fromarray(raster)

    def verify_geometry_and_colors(self, cells, method):
        captured = self.captured(cells)
        quad, detected_method, _ = detect_outer_quad(captured)
        self.assertEqual(detected_method, method)
        self.assertLess(np.max(np.linalg.norm(quad-self.quad, axis=1)), 4.)
        rectified = np.array(warp_image(captured, quad, 160, 120))
        predicted = []
        for cell in range(64):
            row, col = divmod(cell, 8)
            rgb = rectified[row*15+7, col*20+10]
            predicted.append(sum(int(v>127)*bit for v, bit in zip(rgb, (4, 2, 1))))
        self.assertEqual(predicted, list(cells), 'RGB order, grid orientation or geometry changed')

    def test_all_eight_colors_and_asymmetric_payload(self):
        cells = [(i*5+i//8)%8 for i in range(64)]
        for cell in (0, 7, 56, 63): cells[cell] = 7
        cells[1] = 0
        self.verify_geometry_and_colors(cells, 'white_support_outer_hull')

    def test_all_white_start_preserves_full_extent(self):
        self.verify_geometry_and_colors([7]*64, 'white_support_outer_hull')

    def test_end_infers_black_bottom_right_without_cropping(self):
        cells = [0]*64
        for cell in (0, 7, 56): cells[cell] = 7
        self.verify_geometry_and_colors(cells, 'three_white_corner_squares_inferred_BR')

    def test_no_white_support_fails_explicitly(self):
        with self.assertRaises(ValueError):
            detect_outer_quad(Image.new('RGB', (300, 250), (255, 0, 0)))

    def test_border_glare_and_sparse_keyboard_reflection_are_rejected(self):
        cells=[0]*64
        for cell in (0,7,56):cells[cell]=7
        raster=np.array(self.captured(cells))
        raster[:18,10:150]=255
        cv2.line(raster,(20,440),(300,460),(255,255,255),4)
        quad,method,diagnostics=detect_outer_quad(Image.fromarray(raster))
        self.assertEqual(method,'three_white_corner_squares_inferred_BR')
        self.assertLess(np.max(np.linalg.norm(quad-self.quad,axis=1)),4.)
        self.assertTrue(diagnostics['rejected_components'])


if __name__ == '__main__':
    unittest.main()
