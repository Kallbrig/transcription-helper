#!/usr/bin/env python3
"""
YouTube Playlist and Video Downloader
An enhanced version with command-line arguments and additional features
"""

import argparse
import os
import sys
from datetime import datetime

import yt_dlp


def create_parser():
    """Create command line argument parser"""
    parser = argparse.ArgumentParser(
        description='Download YouTube videos and playlists',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    parser.add_argument(
        'url',
        nargs='?',
        help='YouTube URL (video or playlist)',
    )

    parser.add_argument(
        '--cookies', '-c',
        action='store_true',
        help='Use browser cookies for authentication',
    )

    parser.add_argument(
        '--browser', '-b',
        choices=['firefox', 'chrome', 'chromium', 'edge', 'opera', 'safari', 'brave'],
        default='firefox',
        help='Browser to extract cookies from',
    )

    parser.add_argument(
        '-p', '--playlist',
        action='store_true',
        help='Force download as playlist',
    )

    parser.add_argument(
        '-s', '--single',
        action='store_true',
        help='Force download as single video',
    )

    parser.add_argument(
        '-o', '--output-dir',
        default='downloads',
        help='Output directory for downloaded files',
    )

    parser.add_argument(
        '-f', '--format',
        choices=['audio', 'video', 'best'],
        default='audio',
        help='Download format (audio, video with audio, or best quality)',
    )

    parser.add_argument(
        '--playlist-start',
        type=int,
        help='Playlist index to start downloading from',
    )

    parser.add_argument(
        '--playlist-end',
        type=int,
        help='Playlist index to end downloading at',
    )

    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Use interactive mode even if arguments are provided',
    )

    return parser

def format_filename(info_dict):
    """Custom filename formatter for yt-dlp"""
    is_playlist = bool(info_dict.get('playlist_index'))
    timestamp = datetime.now().strftime('%Y%m%d')

    if is_playlist:
        # For playlist items, include the playlist index
        template = f'{timestamp}_%(playlist_index)s-%(title)s.%(ext)s'
    else:
        # For single videos
        template = f'{timestamp}_%(title)s.%(ext)s'

    return template

def get_format_option(format_choice):
    """Convert format choice to yt-dlp format string"""
    format_options = {
        'audio': 'bestaudio/best',
        'video': 'bestvideo+bestaudio/best',
        'best': 'best',
    }
    return format_options.get(format_choice, 'bestaudio/best')

def get_hook_factory(quiet=False):
    """Create progress hooks for yt-dlp"""

    def progress_hook(status):
        if quiet:
            return

        if status['status'] == 'downloading':
            if status.get('_percent_str'):
                percent = status['_percent_str']
                speed = status.get('_speed_str', 'N/A')
                eta = status.get('_eta_str', 'N/A')
                filename = os.path.basename(status['filename'])

                # Truncate filename if too long
                if len(filename) > 40:
                    filename = filename[:37] + '...'

                sys.stdout.write(f'\r{filename} | {percent} | Speed: {speed} | ETA: {eta}')
                sys.stdout.flush()

        elif status['status'] == 'finished':
            sys.stdout.write('\nDownload complete. Converting...\n')

        elif status['status'] == 'error':
            sys.stdout.write('\nError occurred during download\n')

    return progress_hook

def download_content(url, is_playlist=False, output_dir='downloads', format_option='bestaudio/best',
                    playlist_start=None, playlist_end=None, quiet=False, use_cookies=False, browser='firefox'):
    """
    Download a YouTube video or playlist with advanced options
    
    Args:
        url (str): YouTube URL (video or playlist)
        is_playlist (bool): Whether the URL is for a playlist
        output_dir (str): Directory to save downloaded files
        format_option (str): Format to download
        playlist_start (int): Playlist index to start from (optional)
        playlist_end (int): Playlist index to end at (optional)
        quiet (bool): Run with minimal output
        use_cookies (bool): Whether to use browser cookies for authentication
        browser (str): Browser to extract cookies from

    """
    if not url:
        print('Error: No URL provided')
        return False

    # Create output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Configure options for yt-dlp
    ydl_opts = {
        'format': format_option,
        'outtmpl': os.path.join(output_dir, '%(playlist_index)s-%(title)s.%(ext)s' if is_playlist else '%(title)s.%(ext)s'),
        'ignoreerrors': True,  # Skip unavailable videos in a playlist
        'progress_hooks': [get_hook_factory(quiet)],
        'quiet': quiet,
        'no_warnings': quiet,
    }

    # Add browser cookies if requested
    if use_cookies:
        if not quiet:
            print(f'Using cookies from {browser} browser...')
        ydl_opts['cookiesfrombrowser'] = (browser,)

    # Add playlist-specific options
    if is_playlist:
        print(f'Downloading playlist to {output_dir}...')
        if playlist_start is not None:
            ydl_opts['playliststart'] = playlist_start
        if playlist_end is not None:
            ydl_opts['playlistend'] = playlist_end
    else:
        ydl_opts['noplaylist'] = True  # Only download the video, not the playlist
        print(f'Downloading single video to {output_dir}...')

    try:
        # Perform the download
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        print(f'\nDownload completed! Files saved to {os.path.abspath(output_dir)}')
        return True
    except Exception as e:
        print(f'\nError: {e!s}')
        return False

def is_playlist_url(url):
    """Check if the provided URL is likely a playlist URL"""
    return url and ('playlist' in url or 'list=' in url)

def interactive_mode():
    """Interactive command-line interface"""
    try:
        url = input('Enter the YouTube URL (video or playlist): ')
        if not url:
            print('No URL provided. Exiting.')
            return

        # Detect if it's a playlist
        playlist_detected = is_playlist_url(url)
        if playlist_detected:
            print('Playlist URL detected!')

        # Ask for download options
        download_playlists = input(f"Download as {'playlist' if playlist_detected else 'single video'}? (y/n, default: {'y' if playlist_detected else 'n'}): ").lower()
        is_playlist = download_playlists.startswith('y') if download_playlists else playlist_detected

        # Get output directory
        output_dir = input("Enter output directory (default: 'downloads'): ")
        output_dir = output_dir if output_dir else 'downloads'

        # Get format option
        print('\nFormat options:')
        print('1. Audio only (bestaudio/best)')
        print('2. Video with audio (bestvideo+bestaudio/best)')
        print('3. Best quality (best)')
        format_choice = input('Choose format (1-3, default: 1): ')

        format_options = {
            '1': 'audio',
            '2': 'video',
            '3': 'best',
        }
        format_option = format_options.get(format_choice, 'audio')

        # Get playlist range if applicable
        playlist_start = None
        playlist_end = None
        if is_playlist:
            try:
                start_input = input('Start from playlist item (optional, press Enter to skip): ')
                if start_input:
                    playlist_start = int(start_input)

                end_input = input('End at playlist item (optional, press Enter to skip): ')
                if end_input:
                    playlist_end = int(end_input)
            except ValueError:
                print('Invalid input. Using defaults.')

        # Ask about using browser cookies
        use_cookies = input('Use browser cookies for authentication? (y/n, default: n): ').lower().startswith('y')

        browser = 'firefox'
        if use_cookies:
            print('\nAvailable browsers:')
            print('1. Firefox (default)')
            print('2. Chrome')
            print('3. Edge')
            print('4. Safari')
            print('5. Opera')
            browser_choice = input('Choose browser (1-5, default: 1): ')

            browser_options = {
                '1': 'firefox',
                '2': 'chrome',
                '3': 'edge',
                '4': 'safari',
                '5': 'opera',
            }
            browser = browser_options.get(browser_choice, 'firefox')

        # Download the content
        download_content(
            url,
            is_playlist,
            output_dir,
            get_format_option(format_option),
            playlist_start,
            playlist_end,
            False,  # quiet
            use_cookies,
            browser,
        )

    except KeyboardInterrupt:
        print('\nOperation cancelled by user')
    except Exception as e:
        print(f'An error occurred: {e!s}')

def main():
    """Main function to handle command line arguments or interactive mode"""
    parser = create_parser()
    args = parser.parse_args()

    # If no URL provided or interactive mode requested, use interactive mode
    if not args.url or args.interactive:
        interactive_mode()
        return

    # Determine if we're downloading a playlist
    is_playlist = False
    if args.playlist:
        is_playlist = True
    elif args.single:
        is_playlist = False
    else:
        is_playlist = is_playlist_url(args.url)

    # Get format option
    format_option = get_format_option(args.format)

    # Download content
    download_content(
        args.url,
        is_playlist,
        args.output_dir,
        format_option,
        args.playlist_start,
        args.playlist_end,
        False,  # quiet
        args.cookies,
        args.browser,
    )

if __name__ == '__main__':
    main()
