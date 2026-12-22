import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/auto-baoxiao/scripts'))
import preflight as p


def run(phone='android', hints=(), desktop='yes', test='unknown', link='unknown'):
    return p.plan('windows', phone, set(hints), link, desktop, test, ['mail', 'file'],
                  ['A=phone,mail', 'B=phone', 'C=file', 'D=recheck', 'E=human'])


class PreflightTest(unittest.TestCase):
    def test_choices(self):
        self.assertIn('微软', run()['候选连接方式'][0])
        self.assertIn('GlideX', run(link='no')['候选连接方式'][0])
        self.assertEqual(len(run('iphone')['候选连接方式']), 1)
        self.assertIn('GlideX', run('iphone')['候选连接方式'][0])
        self.assertIn('Apple', p.recommend('macos', 'iphone')[0])
        self.assertEqual(p.recommend('windows', 'none'), [])
        self.assertNotIn('scrcpy', str(p.recommend('windows', 'other')))

    def test_harmonyos_distinct_from_android(self):
        data = run('unknown', ['harmonyos', 'phone-link'])
        self.assertEqual(data['手机类型'], 'harmonyos')
        self.assertIn('多屏协同', data['候选连接方式'][0])
        self.assertNotIn('scrcpy', str(data['候选连接方式']))
        self.assertFalse(data['手机操作已验证'])
        self.assertEqual(run('harmonyos', ['android'])['手机类型'], 'harmonyos')

    def test_view_only_or_interrupted(self):
        for test in ('unknown', 'view-only', 'failed'):
            data = run(test=test)
            self.assertFalse(data['手机操作已验证'])
            self.assertEqual(data['本人集中处理'], ['B', 'E'])
            self.assertEqual(data['先查原结果'], ['D'])
            self.assertEqual(data['可继续核对'], [['A','指定邮箱'], ['C','指定文件']])

    def test_passed(self):
        data = run(test='passed')
        self.assertEqual(data['本人集中处理'], ['E'])
        self.assertEqual(data['可继续核对'][1][0], 'B')
        self.assertEqual(data['先查原结果'], ['D'])
        self.assertFalse(run(test='passed', desktop='no')['手机操作已验证'])
        self.assertFalse(run('none', test='passed')['手机操作已验证'])

    def test_detected_devices_are_hints(self):
        for hints, expected in [([], 'unknown'), (['android', 'phone-link'], 'android'),
                                (['android', 'iphone'], 'unknown')]:
            data = run('unknown', hints, test='passed')
            self.assertEqual(data['手机类型'], expected)
            self.assertFalse(data['手机操作已验证'])
        self.assertEqual(run('iphone', ['android'])['手机类型'], 'iphone')

    def test_input_and_nonempty_work(self):
        for items in (['A=file', 'a=phone'], ['A=phone,recheck'], ['A='], ['123=mail']):
            with self.assertRaises(ValueError):
                p.split_tasks(items, ['mail'])
        self.assertEqual(p.split_tasks(['A=phone,mail'], [])['本人集中处理'], ['A'])

    @patch('preflight.subprocess.check_output')
    def test_probe(self, mock):
        mock.side_effect = subprocess.TimeoutExpired('probe', 8)
        self.assertEqual(p.probe('macos')[0], set())
        mock.side_effect = None
        mock.return_value = b'    iPhone:\n       Serial Number: example\n'
        self.assertEqual(p.probe('macos')[0], {'iphone'})
        mock.return_value = b'phone-link\r\nandroid\r\nsecret\r\n'
        with patch.dict(p.os.environ, {'SystemRoot': str(Path.cwd())}):
            self.assertEqual(p.probe('windows')[0], {'phone-link', 'android'})

    @patch('preflight.probe', side_effect=AssertionError)
    def test_default_no_probe(self, mock):
        with patch.object(sys, 'argv', ['preflight']), patch('builtins.print') as out:
            p.main()
            self.assertFalse(json.loads(out.call_args.args[0])['手机操作已验证'])
