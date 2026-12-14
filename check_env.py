import sys

import cv2
import torch
import ultralytics

print("Python:", sys.version.split()[0])
print("PyTorch:", torch.__version__)
print("Ultralytics:", ultralytics.__version__)
print("OpenCV:", cv2.__version__)
print("CUDA available:", torch.cuda.is_available())

x = torch.rand(2, 3)
print("Tensor test shape:", tuple((x @ x.T).shape))
