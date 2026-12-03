"""스트림 진단: 어느 단계에서 막히는지만 출력한다 (원인 판단은 결과를 보고 사람이 한다).
사용: 아래 URL 을 보드 주소로 바꾸고 실행. 결과 전체를 복사해서 보내 준다.
"""
import sys
import platform
import time
import urllib.request

URL = "http://192.168.1.46/stream"   # ★ 보드 주소 + /stream

print("== 0. 환경 ==")
print("python :", sys.version.split()[0], platform.platform())
try:
    import cv2
    print("opencv :", cv2.__version__)
    info = cv2.getBuildInformation()
    for line in info.splitlines():
        if "FFMPEG" in line or "GStreamer" in line:
            print("  build :", line.strip())
except Exception as ex:
    print("opencv 불러오기 실패:", repr(ex))
    cv2 = None

try:
    from importlib.metadata import distributions
    found = sorted({(d.metadata["Name"] or "") + " " + d.version
                    for d in distributions()
                    if "opencv" in (d.metadata["Name"] or "").lower()})
    print("설치된 opencv 패키지:", found if found else "없음")
except Exception as ex:
    print("패키지 목록 확인 실패:", repr(ex))

print("\n== 1. 보드에 연결 (urllib) ==")
buf = b""
try:
    t0 = time.time()
    resp = urllib.request.urlopen(URL, timeout=10)
    print("연결 성공", round(time.time() - t0, 2), "초 / 상태:", resp.status)
    print("Content-Type:", resp.headers.get("Content-Type"))
    t0 = time.time()
    while time.time() - t0 < 3 and len(buf) < 200000:
        chunk = resp.read(4096)
        if not chunk:
            break
        buf += chunk
    print("3초 동안 받은 바이트:", len(buf))
    print("JPEG 시작 마커 개수:", buf.count(b"\xff\xd8"), "/ 끝 마커 개수:", buf.count(b"\xff\xd9"))
    resp.close()
except Exception as ex:
    print("실패:", repr(ex))
time.sleep(5)   # 보드는 한 곳만 받으므로 앞 접속이 끝나길 기다린다

print("\n== 2. VideoCapture ==")
if cv2 is not None:
    for name, backend in (("기본", None), ("FFMPEG", getattr(cv2, "CAP_FFMPEG", None))):
        try:
            cap = cv2.VideoCapture(URL) if backend is None else cv2.VideoCapture(URL, backend)
            opened = cap.isOpened()
            ok = False
            if opened:
                ok, _ = cap.read()
            print(name, "-> isOpened:", opened, "/ read:", ok)
            cap.release()
        except Exception as ex:
            print(name, "예외:", repr(ex))
        time.sleep(5)   # 다음 접속 전에 보드가 정리될 시간
print("\n끝. 1단계 성공 + 2단계 실패면 '보드·네트워크는 되고 OpenCV 쪽이 문제', 1단계 실패면 '네트워크/보드/주소 쪽'을 먼저 본다(참고용).")
