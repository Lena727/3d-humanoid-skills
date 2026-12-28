set -eu
ffmpeg -v error -y -framerate 24 -i frames/%03d.png -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart -an squat.mp4
ffmpeg -v error -y -framerate 24 -i frames/%03d.png -c:v libwebp_anim -quality 78 -loop 0 -an squat.webp
