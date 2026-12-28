set -eu
ffmpeg -v error -y -framerate 30 -i frames/%03d.png -filter_complex "[0:v]split[a][b];[a]palettegen=max_colors=192:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" -loop 0 tap.gif
ffmpeg -v error -y -framerate 30 -i frames/%03d.png -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart -an tap.mp4
ls -lh tap.*
ffmpeg -v error -y -framerate 30 -i frames/%03d.png -c:v libwebp_anim -quality 83 -loop 0 -an tap.webp
