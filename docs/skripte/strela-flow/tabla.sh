# bash tabla.sh video.mp4 izlaz.jpg [fps]
ffmpeg -v error -y -i "$1" -vf "fps=${3:-2},scale=300:-1,drawtext=text='%{pts}':fontsize=24:fontcolor=yellow:box=1:boxcolor=black:x=5:y=5,tile=8x4" -frames:v 1 "$2" 2>/dev/null
