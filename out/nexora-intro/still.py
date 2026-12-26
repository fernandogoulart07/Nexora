# the still of her as the site shows it with MANDY : OFF → $NXV_WORK/still.png
import glob, os
from PIL import Image
Image.open(glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/../../assets/mandy.*.webp')[0]).convert('RGBA').save(os.environ['NXV_WORK'] + '/still.png')
