import asyncio, subprocess, sys, time
from pathlib import Path
from playwright.async_api import async_playwright
W = Path('/home/claude/hcrm_demo/brag-output/work')
FPS, DUR = 30, 72.0
N = int(FPS * DUR)
out = sys.argv[1] if len(sys.argv) > 1 else str(W / 'video_noaudio.mp4')
async def main():
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
                           '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', str(FPS), out], stdin=subprocess.PIPE)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1920, 'height': 1080})
        await pg.goto((W / 'comp/index.html').as_uri()); await pg.evaluate('window.ready')
        t0 = time.time()
        for i in range(N):
            await pg.evaluate(f'render({i / FPS})')
            buf = await pg.screenshot(type='jpeg', quality=96)
            ff.stdin.write(buf)
            if i % 150 == 0: print(f'{i}/{N} {time.time() - t0:.0f}s', flush=True)
        await b.close()
    ff.stdin.close(); ff.wait(); print('done', out)
asyncio.run(main())
