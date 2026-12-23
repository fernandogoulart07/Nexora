#!/bin/bash
# Prepares a new machine to draw the detective: models of the face, recorded instruments, three.js and the Python packages.
#   bash setup.sh FOLDER            → FOLDER/models, FOLDER/band, FOLDER/work, FOLDER/env.sh   (about 9 GB; the band alone is 7)
#   PART=face|band|js bash setup.sh FOLDER    only one part, so that they can run at the same time
set -e; F=$(mkdir -p "${1:?folder}" && cd "$1" && pwd); PART=${PART:-face band js}; mkdir -p $F/models $F/band $F/work
get() { [ -s "$F/models/$1" ] || { curl -fsSL --retry 4 -o "$F/models/$1.tmp" "$2" && mv "$F/models/$1.tmp" "$F/models/$1"; }; }
if [[ " $PART " == *" face "* ]]; then
  B=https://github.com/facefusion/facefusion-assets/releases/download/models-3.0.0
  for m in live_portrait_feature_extractor live_portrait_motion_extractor live_portrait_eye_retargeter live_portrait_lip_retargeter live_portrait_stitcher live_portrait_generator gfpgan_1.4 real_esrgan_x4 clear_reality_x4; do get $m.onnx $B/$m.onnx & done
  get depth.onnx https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx &
  get w2v_model_quantized.onnx https://huggingface.co/Xenova/wav2vec2-base-960h/resolve/main/onnx/model_quantized.onnx & get w2v_vocab.json https://huggingface.co/Xenova/wav2vec2-base-960h/resolve/main/vocab.json & wait
  mkdir -p $F/models/ditto; for m in ditto_onnx/hubert.onnx ditto_onnx/lmdm_v0.4_hubert.onnx ditto_cfg/v0.4_hubert_cfg_trt.pkl; do get ditto/${m#*/} https://huggingface.co/digital-avatar/ditto-talkinghead/resolve/main/$m & done
  get landmark.onnx https://huggingface.co/warmshao/FasterLivePortrait/resolve/main/liveportrait_onnx/landmark.onnx & wait
  pip install -q numpy scipy pillow opencv-python-headless onnxruntime scikit-image soundfile fonttools brotli; pip install -q openvino --no-deps --target $F/ov || true
fi
repo() { local d=$F/band/$1; shift; [ -d $d/.git ] || { mkdir -p $(dirname $d); GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/${d#$F/band/} $d; }; [ $# -gt 0 ] && printf '%s\n' "$@" | git -C $d sparse-checkout set --no-cone --stdin; git -C $d checkout -q; }
if [[ " $PART " == *" band "* ]]; then
  repo sgossner/vsco-2-ce '/LICENSE*' /Brass/Trumpet/ /Brass/OldTrombone/ '/Brass/Tenor Trombone/' '/Brass/F Horn/mute/' /Brass/Tuba/stac/ '/Strings/Cello Section/' '/Strings/Viola Section/' '/Strings/Violin Section/' /Percussion/ /Woodwinds/Clarinet/ /Woodwinds/Bassoon/ /Woodwinds/Flute/ &
  repo sgossner/vcsl '/LICENSE*' '/Aerophones/Reed Aerophones/Tenor Saxophone/' '/Aerophones/Reed Aerophones/Saxello/' '/Aerophones/Free Aerophones/Harmonica-Hohner-Super64/Sustains/' '/Chordophones/Zithers/Grand Piano, Steinway B/' '/Chordophones/Zithers/Upright Piano, Knight/' '/Chordophones/Composite Chordophones/Concert Harp/' '/Chordophones/Composite Chordophones/Strumstick/' '/Idiophones/Friction Idiophones/Wine Glasses/Sustains/' '/Idiophones/Struck Idiophones/Vibraphone/' '/Idiophones/Struck Idiophones/Xylophone/' '/Idiophones/Struck Idiophones/Claps/' '/Idiophones/Struck Idiophones/Suspended Cymbal 1/' '/Idiophones/Struck Idiophones/Woodblock/' '/Idiophones/Struck Idiophones/Gong 1/' '/Idiophones/Struck Idiophones/Tambourine 1/' '/Membranophones/Struck Membranophones/Bongos/' &
  repo sfzinstruments/karoryfer.meatbass & repo sfzinstruments/karoryfer.swirly-drums '/*' '!/GUI/' '!/Resources/pictures/' & wait
fi
if [[ " $PART " == *" js "* ]]; then (cd $F/work; [ -f package.json ] || npm init -y > /dev/null; npm i --silent three@0.188); fi
echo "export NXV_WORK=$F/work NXV_MODELS=$F/models NXV_BAND=$F/band; [ -d $F/ov ] && export NXV_OV=$F/ov" > $F/env.sh; echo "ready: source $F/env.sh"
