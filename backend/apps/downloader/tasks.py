import os
import logging
from pathlib import Path

from celery import shared_task
from django.utils import timezone
from django.conf import settings

from .models import DownloadTask

logger = logging.getLogger('apps.downloader')


@shared_task(bind=True, max_retries=3)
def process_download(self, task_id: int) -> dict:
    task = DownloadTask.objects.get(id=task_id)
    task.status = 'processing'
    task.save(update_fields=['status'])

    try:
        if task.source == 'youtube':
            result = _download_youtube(task)
        elif task.source == 'instagram':
            result = _download_instagram(task)
        elif task.source == 'tiktok':
            result = _download_tiktok(task)
        elif task.source == 'facebook':
            result = _download_facebook(task)
        elif task.source == 'pinterest':
            result = _download_pinterest(task)
        elif task.source in ('twitter', 'threads'):
            result = _download_twitter(task)
        else:
            result = _download_generic(task)

        task.status = 'completed'
        task.completed_at = timezone.now()
        task.save(update_fields=['status', 'completed_at'])
        return {'status': 'success', 'task_id': task_id}

    except Exception as e:
        logger.error(f'Download failed for task {task_id}: {e}')
        task.status = 'failed'
        task.error_message = str(e)
        task.save(update_fields=['status', 'error_message'])
        return {'status': 'failed', 'error': str(e)}


def _download_youtube(task: DownloadTask) -> dict:
    import yt_dlp

    output_dir = Path(settings.MEDIA_ROOT) / 'downloads' / str(task.user_id)
    output_dir.mkdir(parents=True, exist_ok=True)

    format_spec = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
    if task.media_type == 'audio':
        format_spec = 'bestaudio/best'
        outtmpl = str(output_dir / '%(title)s.%(ext)s')
    else:
        outtmpl = str(output_dir / '%(title)s.%(ext)s')

    def progress_hook(d):
        if d['status'] == 'downloading':
            task.progress = min(99, int(float(d.get('downloaded_bytes', 0)) / float(d.get('total_bytes', 1)) * 100))
            task.save(update_fields=['progress'])

    ydl_opts = {
        'format': format_spec,
        'outtmpl': outtmpl,
        'progress_hooks': [progress_hook],
    }

    if task.media_type == 'audio':
        ydl_opts['postprocessors'] = [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}]

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(task.url, download=True)
        task.title = info.get('title', '')
        task.thumbnail_url = info.get('thumbnail', '')
        task.duration = info.get('duration', 0)
        filename = ydl.prepare_filename(info)
        if task.media_type == 'audio':
            filename = Path(filename).with_suffix('.mp3')
        task.file_url = f'/media/downloads/{task.user_id}/{Path(filename).name}'
        task.progress = 100
        task.save(update_fields=['title', 'thumbnail_url', 'duration', 'file_url', 'progress'])

    return {'success': True}


def _download_instagram(task: DownloadTask) -> dict:
    import subprocess
    output_dir = Path(settings.MEDIA_ROOT) / 'downloads' / str(task.user_id)
    output_dir.mkdir(parents=True, exist_ok=True)
    output = str(output_dir / '%(title)s.%(ext)s')

    cmd = ['yt-dlp', '-o', output, '--no-check-certificates', task.url]
    if task.media_type == 'audio':
        cmd.extend(['-x', '--audio-format', 'mp3'])

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise Exception(result.stderr)

    files = list(output_dir.glob('*'))
    if files:
        latest = max(files, key=os.path.getmtime)
        task.file_url = f'/media/downloads/{task.user_id}/{latest.name}'
        task.title = latest.stem
        task.progress = 100
        task.save(update_fields=['file_url', 'title', 'progress'])

    return {'success': True}


def _download_tiktok(task: DownloadTask) -> dict:
    import yt_dlp
    output_dir = Path(settings.MEDIA_ROOT) / 'downloads' / str(task.user_id)
    output_dir.mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        'outtmpl': str(output_dir / '%(title)s.%(ext)s'),
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(task.url, download=True)
        task.title = info.get('title', '')
        task.thumbnail_url = info.get('thumbnail', '')
        task.duration = info.get('duration', 0)
        filename = ydl.prepare_filename(info)
        task.file_url = f'/media/downloads/{task.user_id}/{Path(filename).name}'
        task.progress = 100
        task.save(update_fields=['title', 'thumbnail_url', 'duration', 'file_url', 'progress'])

    return {'success': True}


def _download_facebook(task: DownloadTask) -> dict:
    return _download_tiktok(task)


def _download_pinterest(task: DownloadTask) -> dict:
    return _download_tiktok(task)


def _download_twitter(task: DownloadTask) -> dict:
    return _download_tiktok(task)


def _download_generic(task: DownloadTask) -> dict:
    return _download_tiktok(task)
