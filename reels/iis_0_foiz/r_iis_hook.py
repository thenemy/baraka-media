"""Новый хук ИИС (8 с) + хвост опубликованного ролика с 4.9 с.
python3 r_iis_hook.py test 1 4 7.5 | python3 r_iis_hook.py hook.mp4 ; затем склейка (см. join())"""
import sys; sys.path.insert(0, '/home/claude/rm')
from remake import *

# тайминги дубля 1 (x3RGu5weuZxNGzadkD7y); при другом дубле — сдвиг ~+0.1 с
T_MEN, T_YARIM, T_SOM, T_QONUN, T_END = 2.95, 4.25, 4.9, 6.75, 7.95


def d_hook(cv, t, lt):
    # карточки «SIZ 12%» и «MEN 0%» бок о бок
    a1 = seg(t, 0.9, 1.3); a2 = seg(t, T_MEN, T_MEN + 0.35)
    if a1 > 0:
        card(cv, (90, 1120, 520, 1500), a1)
        text_at(cv, (305, 1180), 'SIZ', 44, GREY, IB, a1, 'mm')
        text_at(cv, (305, 1330), '12%', 140, RED, IX, a1, 'mm')
        text_at(cv, (305, 1450), 'butun oylikdan', 32, INK, IM, a1, 'mm')
    OFF[0] = 0
    if a2 > 0:
        card(cv, (560, 1120, 990, 1500), a2, fill=(255, 255, 255))
        text_at(cv, (775, 1180), 'MEN', 44, GREY, IB, a2, 'mm')
        text_at(cv, (775, 1330), '0%', 140, GREEN2, IX, seg(t, T_SOM, T_SOM + 0.3), 'mm')
        text_at(cv, (775, 1450), 'oylikning yarmidan', 32, INK, IM, seg(t, T_YARIM, T_YARIM + 0.3), 'mm')
    if t > T_QONUN: pill(cv, 540, 1590, 'QONUNIY · SK 378-modda', (255, 255, 255), GREEN, sz=44, h=92, anchor='m')


S = [
    dict(t0=0, t1=T_MEN - 0.05, clip=(f'{ST}/counting money .mp4', 8.0), head='Oylikdan 12% soliq toʻlaysiz.', hl=['12%'], draw=d_hook),
    dict(t0=T_MEN - 0.05, t1=99, clip=(f'{ST}/counting money .mp4', 1.0), head='Men esa oyligimning yarmidan 0 soʻm toʻlasam boʻladi.', hsize=64, hl=['0', 'yarmidan'], draw=d_hook),
]


def join(hook, old='/home/claude/baraka-media/reels/iis_0_foiz/iis_0_foiz.mp4', out='/home/claude/w/iis_v4.mp4', cut=4.9):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', hook, '-ss', str(cut), '-i', old, '-filter_complex',
                    '[0:v]fps=30,format=yuv420p,setsar=1[v0];[1:v]fps=30,format=yuv420p,setsar=1[v1];'
                    '[0:a]aresample=44100,aformat=channel_layouts=stereo[a0];[1:a]aresample=44100,aformat=channel_layouts=stereo[a1];'
                    '[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]', '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)


if __name__ == '__main__':
    A = os.environ.get('VO', '/home/claude/w/sil.wav')
    if sys.argv[1] == 'test': render(S, A, '/home/claude/w/t_iis.jpg', T_END, 'SOLIQ · 0%', test=[float(x) for x in sys.argv[2:]])
    elif sys.argv[1] == 'join': join(sys.argv[2])
    else: render(S, A, sys.argv[1], T_END, 'SOLIQ · 0%')
