import os

import yt_dlp


def download_content(url, is_playlist=False, output_dir='downloads', format_option='bestaudio/best',
                    use_cookies=False, browser='firefox', audio_format=None):
    """
    Download a YouTube video or playlist
    
    Args:
        url (str): YouTube URL (video or playlist)
        is_playlist (bool): Whether the URL is for a playlist
        output_dir (str): Directory to save downloaded files
        format_option (str): Format to download (e.g. 'bestaudio/best', 'bestvideo+bestaudio/best')
        use_cookies (bool): Whether to use browser cookies
        browser (str): Browser to extract cookies from (default: firefox)
        audio_format (str): Convert audio to this format (e.g. 'mp3', 'aac', 'm4a', None to keep original)

    """
    # Create output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Configure options for yt-dlp
    ydl_opts = {
        'format': format_option,
        'outtmpl': os.path.join(output_dir, '%(playlist_index)s-%(title)s.%(ext)s' if is_playlist else '%(title)s.%(ext)s'),
        'ignoreerrors': True,  # Skip unavailable videos in a playlist
    }

    # Add audio conversion if requested
    if (audio_format and format_option.startswith('audio')) or format_option.startswith('bestaudio'):
        print(f'Will convert audio to {audio_format} format...')
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': audio_format,
            'preferredquality': '192',  # Default quality (you can make this configurable too)
        }]

    # Add browser cookies if requested
    if use_cookies:
        print(f'Using cookies from {browser} browser...')
        ydl_opts['cookiesfrombrowser'] = (browser,)

    # Add playlist-specific options if needed
    if is_playlist:
        print(f'Downloading playlist to {output_dir}...')
        # You can uncomment and modify these options as needed
        # ydl_opts['playliststart'] = 1  # Start from this index
        # ydl_opts['playlistend'] = 10  # End at this index
        # ydl_opts['playlistreverse'] = False  # Download playlist in reverse order
        # ydl_opts['noplaylist'] = False  # Download the whole playlist
    else:
        print(f'Downloading single video to {output_dir}...')

    # Perform the download
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    print(f'Download completed! Files saved to {os.path.abspath(output_dir)}')

def is_playlist_url(url):
    """Check if the provided URL is likely a playlist URL"""
    return 'playlist' in url or 'list=' in url

if __name__ == '__main__':
    url = input('Enter the YouTube URL (video or playlist): ')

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
        '1': 'bestaudio/best',
        '2': 'bestvideo+bestaudio/best',
        '3': 'best',
    }
    format_option = format_options.get(format_choice, 'bestaudio/best')

    # If audio only, ask for audio format conversion
    audio_format = None
    if format_choice == '1' or format_choice == '':
        print('\nAudio format options:')
        print('1. MP3')
        print('2. M4A (AAC)')
        print('3. WAV')
        print('4. FLAC')
        print('5. Original format (no conversion)')
        audio_choice = input('Choose audio format (1-5, default: 1): ')

        audio_formats = {
            '1': 'mp3',
            '2': 'm4a',
            '3': 'wav',
            '4': 'flac',
            '5': None,
        }
        audio_format = audio_formats.get(audio_choice, 'mp3')

    # Ask about using browser cookies
    use_cookies = input('Use Firefox browser cookies? (y/n, default: n): ').lower().startswith('y')

    # Download the content
    download_content(url, is_playlist, output_dir, format_option, use_cookies, 'firefox', audio_format)
