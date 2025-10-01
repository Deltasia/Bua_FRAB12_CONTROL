import cv2

# ขอพุชหน่อย

cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
ret, frame = cap.read()
print("ret=", ret)
if ret:
    cv2.imshow("Test", frame)
    cv2.waitKey(0)
cap.release()
cv2.destroyAllWindows()