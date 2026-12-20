"""Read local video metadata only. No network, uploads, transcription or writes."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

def inspect_video(video_path):
    path = Path(video_path).expanduser().resolve()
    if not path.is_file():
        raise ValueError('视频文件不存在；网页AI不能仅凭本地路径读取另一台电脑的文件。')
    ffprobe = shutil.which('ffprobe')
    if not ffprobe:
        raise ValueError('当前环境没有ffprobe；可用宿主媒体信息或用户提供的时长，不自动安装。')
    result = subprocess.run(
        [ffprobe, '-v', 'error', '-show_entries',
         'format=duration:stream=index,codec_type,width,height', '-of', 'json', str(path)],
        capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=45,
    )
    if result.returncode:
        raise ValueError('无法读取媒体信息；确认文件完整且可播放，不代表视频内容违规。')
    data = json.loads(result.stdout)
    raw_duration = data.get('format', {}).get('duration')
    seconds = float(raw_duration) if raw_duration not in (None, 'N/A') else None
    streams = data.get('streams', [])
    return {
        'ok': True,
        'duration_seconds': round(seconds, 3) if seconds is not None else None,
        'has_audio': any(s.get('codec_type') == 'audio' for s in streams),
        'video_streams': [
            {'width': s.get('width'), 'height': s.get('height')}
            for s in streams if s.get('codec_type') == 'video'
        ],
        'scope': '仅媒体元数据；未转录、未观看、不能据此拆解文案和声音画面。',
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video')
    args = parser.parse_args()
    try:
        report = inspect_video(args.video)
    except (ValueError, OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        print(json.dumps({'ok': False, 'message': str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
