import cv2
import numpy as np
import urllib.request
from ultralytics import YOLO

URL = "http://192.168.1.46/stream" # 보드 URL을 입력하세요.

def frames(url):
  resp = urllib.request.urlopen(url, timeout=10)

  buf = b""
  while True:
      chunk = resp.read(4096)
      if not chunk:
          break
      buf += chunk
      while True:
          s = buf.find(b"\xff\xd8")
          e = buf.find(b"\xff\xd9", s + 2) if s != -1 else -1
          if s == -1 or e == -1:
              break
          img = cv2.imdecode(np.frombuffer(buf[s:e + 2], np.uint8), cv2.IMREAD_COLOR)
          buf = buf[e + 2:]
          if img is not None:
              yield img

model = YOLO("yolo26n.pt")

for frame in frames(URL):
  # frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)   # 옆으로 누우면 # 를 지운다
  result = model.predict(frame, conf=0.25, verbose=False)[0]
  cv2.imshow("D43", result.plot())
  if cv2.waitKey(1) == 27:     # ESC 로 끝낸다
      break