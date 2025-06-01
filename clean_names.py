from pathlib import Path


def clean_names():
    downloads = Path('downloads')
    for mp3 in downloads.glob('*.txt'):
        # Remove punctuation from stem
        stem = mp3.stem.replace('’', '').replace('＂', '') \
            .replace('＂', '').replace('.', '').replace(',', '') \
            .replace('!', '').replace('？', '').replace(':', '') \
            .replace(';', '').replace('"', '').replace("'", '') \
            .replace('”', '').replace('“', '')
        out_txt : Path = downloads / f'{stem}.txt'

        mp3.rename(out_txt)


if __name__ == '__main__':
    clean_names()
