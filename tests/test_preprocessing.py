from io import BytesIO
from pathlib import Path
import tempfile
import unittest

from PIL import Image, ImageDraw

from scummvision.cli import digest
from scummvision.preprocessing import export_game_view, game_view_profile


class GameViewTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def fixture(self, size, format, source_type):
        image = Image.new('RGB', size, 'black')
        draw = ImageDraw.Draw(image)
        if size == (960, 720):
            draw.rectangle((10, 10, 70, 60), fill='white')  # host controls
            draw.rectangle((153, 115, 805, 604), fill=(10, 20, 30))
            draw.rectangle((280, 220, 410, 390), fill='black')  # intentional scene black
            draw.rectangle((170, 550, 760, 590), fill='green')  # game HUD
        stream = BytesIO(); image.save(stream, format)
        data = stream.getvalue()
        source = self.root / ('source.jpg' if format == 'JPEG' else 'source.png')
        source.write_bytes(data)
        row = {'width':size[0], 'height':size[1], 'mime_type':'image/jpeg' if format=='JPEG' else 'image/png',
               'sha256':digest(data), 'provenance':[{'source_type':source_type}]}
        return source, row

    def test_crop_is_exact_decoded_rectangle_and_preserves_source_and_dark_content(self):
        source, row = self.fixture((960,720),'JPEG','agentscumm_run')
        before = source.read_bytes()
        target = self.root/'crop.png'
        result = export_game_view(source,row,target,game_view_profile(row))
        with Image.open(source) as original, Image.open(target) as crop:
            expected = original.convert('RGB').crop((153,115,806,605))
            self.assertEqual(crop.size,(653,490))
            self.assertEqual(crop.convert('RGB').tobytes(),expected.tobytes())
        self.assertEqual(source.read_bytes(),before)
        self.assertEqual(result['source_sha256'],row['sha256'])
        self.assertEqual(result['sha256'],digest(target.read_bytes()))
        self.assertTrue(result['crop_applied'])

    def test_catalog_images_are_not_recropped_or_reencoded(self):
        source,row=self.fixture((640,480),'PNG','scummweb_catalog')
        target=self.root/'copy.png'
        result=export_game_view(source,row,target,game_view_profile(row))
        self.assertEqual(target.read_bytes(),source.read_bytes())
        self.assertFalse(result['crop_applied'])
        self.assertEqual(result['crop_box'],[0,0,640,480])

    def test_unknown_layout_or_wrong_source_fails_closed(self):
        for size,format,source_type in [((800,600),'JPEG','agentscumm_run'),
                                       ((960,720),'JPEG','scummweb_catalog'),
                                       ((640,480),'PNG','agentscumm_run')]:
            _,row=self.fixture(size,format,source_type)
            with self.assertRaisesRegex(ValueError,'No reviewed'):
                game_view_profile(row)

    def test_tampered_source_is_rejected_before_writing_a_crop(self):
        source,row=self.fixture((960,720),'JPEG','agentscumm_run')
        source.write_bytes(source.read_bytes()+b'tampered')
        target=self.root/'crop.png'
        with self.assertRaisesRegex(ValueError,'checksum'):
            export_game_view(source,row,target,game_view_profile(row))
        self.assertFalse(target.exists())
