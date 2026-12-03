#!/bin/bash
# key src start dur cropx  (1280x720 -> crop 660x600 @ x,0 -> 1000x905)
cd /home/claude/s2
cut() { mkdir -p fr_$1; rm -f fr_$1/*.jpg; ffmpeg -v error -y -ss $3 -t $4 -i $2 -vf "fps=30,crop=660:600:$5:0,scale=1000:905" -q:v 3 fr_$1/%04d.jpg; }
cut h0   g6.mp4 121.5 3.2 110
cut h1   g6.mp4 131.0 3.6 600
cut jen  g5.mp4 5.0   3.8 310
cut muk  g6.mp4 9.0   3.6 150
cut qoi  g6.mp4 117.5 1.6 150
cut har  g6.mp4 35.0  3.3 200
cut qol  g5.mp4 143.0 2.8 150
cut sin  g5.mp4 0.5   3.1 560
cut his  g6.mp4 137.0 2.0 380
cut pul  g6.mp4 177.0 2.3 310
cut yub  g6.mp4 149.0 3.4 150
mkdir -p fr_les fr_mon; rm -f fr_les/*.jpg fr_mon/*.jpg
ffmpeg -v error -y -ss 0 -t 6.6 -i les.mp4 -vf "fps=30,crop=818:740:910:225,scale=1000:905" -q:v 3 fr_les/%04d.jpg
ffmpeg -v error -y -ss 2 -t 4.8 -i money.mp4 -vf "fps=30,crop=1080:977:0:470,scale=1000:905" -q:v 3 fr_mon/%04d.jpg
ls -d fr_* | while read d; do echo "$d $(ls $d | wc -l)"; done
