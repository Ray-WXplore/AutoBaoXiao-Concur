"""Offline host hints and next actions. No pairing, access grants or business operations."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# Fixed queries only. Never forward raw device names, serial numbers or shell errors.
WIN_PROBE = r"""
$ErrorActionPreference = 'Stop'
if (Get-AppxPackage -Name Microsoft.YourPhone -ErrorAction SilentlyContinue) {
    'phone-link'
}
Get-PnpDevice -PresentOnly -ErrorAction Stop | Where-Object {
    $_.Class -in @('USB','WPD','AndroidUsbDeviceClass','AndroidDevice')
} | ForEach-Object {
    if ($_.FriendlyName -match '\biPhone\b') { 'iphone' }
    if ($_.FriendlyName -match '\bHarmonyOS\b') { 'harmonyos' }
    if ($_.FriendlyName -match '\bAndroid\b') { 'android' }
}
"""
PHONE_TYPES = ('android', 'iphone', 'harmonyos', 'other', 'none', 'unknown')
METHODS = {'file': '指定文件', 'mail': '指定邮箱', 'web': '获准网页', 'phone': '已测手机窗口'}
FALLBACK = '先查已获准的文件、邮箱或网页。手机独有的材料集中请本人导出。'


def host_os():
    if sys.platform == 'win32':
        return 'windows'
    if sys.platform == 'darwin':
        return 'macos'
    return 'other'


def probe(system):
    """Optional coarse USB clues. An absent hint does not imply an absent phone."""
    if system == 'windows':
        shell = Path(os.environ.get('SystemRoot', '')) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
        if not shell.is_absolute():
            return set(), '检测受限'
        cmd = [str(shell), '-NoProfile', '-NonInteractive', '-Command', WIN_PROBE]
    elif system == 'macos':
        cmd = ['/usr/sbin/system_profiler', 'SPUSBDataType', '-detailLevel', 'mini']
    else:
        return set(), '当前执行环境不支持设备检测'
    try:
        data = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=8)
    except (OSError, subprocess.SubprocessError):
        return set(), '检测受限'
    if system == 'windows':
        hints = set(data.decode('ascii', errors='replace').splitlines()) & {'android', 'iphone', 'harmonyos', 'phone-link'}
    else:
        hints = set(re.findall(r'(?im)^\s*(iphone|android|harmonyos)\b[^\n]*:\s*$', data.decode('utf-8', 'replace').lower()))
    return hints, '仅供核实，未配对'


def recommend(system, phone, link='unknown'):
    if phone == 'none':
        return []
    if phone == 'unknown':
        return ['需要手机时确认手机类型和型号']
    if system == 'windows':
        if phone == 'harmonyos':
            return ['华为 Windows 电脑先查多屏协同适配表', '其他电脑优先传指定文件或使用获准邮箱']
        if phone == 'iphone':
            return ['GlideX 镜像与电脑控制（需蓝牙和辅助触控）']
        if phone == 'android':
            choices = ['GlideX 镜像与电脑控制', '经单位许可才考虑 scrcpy（USB 调试）']
            if link != 'no':
                choices.insert(0, '微软手机连接' if link == 'yes' else '先查微软手机连接的中国区机型和手机屏幕支持')
            return choices
    if system == 'macos' and phone == 'iphone':
        return ['Apple iPhone 镜像']
    return ['按实际设备查厂商官方互联说明，未验证前由本人导出']


def split_tasks(items, available):
    """One task per row or missing material. Channels are alternatives, never grants."""
    queues = {k: [] for k in ('可继续核对', '本人集中处理', '先查原结果')}
    seen = set()
    for item in items:
        code, _, options = item.partition('=')
        if not re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,15}', code) or code.lower() in seen:
            raise ValueError('请使用不重复的短代号，如 A1、A2')
        seen.add(code.lower())
        if options == 'recheck':
            queues['先查原结果'].append(code)
        elif options == 'human':
            queues['本人集中处理'].append(code)
        else:
            choices = set(options.split(','))
            if not choices.issubset(METHODS):
                raise ValueError('每项需指定 file,mail,web,phone 中的可替代来源，或单写 human 或 recheck')
            route = next((v for k, v in METHODS.items() if k in choices and k in available), None)
            if route:
                queues['可继续核对'].append([code, route])
            else:
                queues['本人集中处理'].append(code)
    return queues


def plan(system, phone, hints, link, desktop, test, channels, items):
    detected = sorted(hints & {'android', 'iphone', 'harmonyos'})
    source = '用户或客户端已指定'
    if phone == 'unknown':
        source = '未知'
        if len(detected) == 1:
            phone, source = detected[0], '设备线索，需确认目标手机'
        elif detected:
            source = '多种设备，需确认目标手机'
    ready = (source == '用户或客户端已指定' and phone != 'none' and desktop == 'yes'
             and test == 'passed')
    available = set(channels) & {'mail', 'web', 'file'}
    if ready:
        available.add('phone')
    routes = recommend(system, phone, link)
    if ready:
        next_step = '按当前授权核对。换应用需复查画面和输入，禁止自动提交。'
    elif phone == 'none' or desktop == 'no' or test in ('view-only', 'failed'):
        next_step = FALLBACK
    else:
        next_step = '先走可用渠道。如仍需手机，确认目标设备并在获准后测试手机计算器。'
    return {'执行环境': system, '手机类型': phone, '类型依据': source,
            '检测到手机连接应用': '是，机型支持仍需核对' if 'phone-link' in hints else '未知',
            '候选连接方式': routes, '本次可用渠道': [METHODS[k] for k in METHODS if k in available],
            '手机操作已验证': ready, '下一步': next_step, **split_tasks(items, available)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', action='store_true', help='获准后仅查连接设备类别线索和 Windows 手机连接')
    parser.add_argument('--phone', choices=PHONE_TYPES, default='unknown')
    parser.add_argument('--phone-link', choices=('yes', 'no', 'unknown'), default='unknown')
    parser.add_argument('--desktop', choices=('yes', 'no', 'unknown'), default='unknown')
    parser.add_argument('--test', choices=('passed', 'view-only', 'failed', 'unknown'), default='unknown')
    parser.add_argument('--available', nargs='+', choices=('file', 'mail', 'web'), default=[])
    parser.add_argument('--item', action='append', default=[], help='匿名代号及可替代渠道，如 A=mail,phone')
    args = parser.parse_args()
    system = host_os()
    hints, note = probe(system) if args.probe else (set(), '未探测设备')
    try:
        result = plan(system, args.phone, hints, args.phone_link, args.desktop, args.test, args.available, args.item)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps({'检测': note, **result}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
