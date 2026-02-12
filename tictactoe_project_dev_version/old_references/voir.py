import cv2 as cv
import numpy

cam = cv.VideoCapture(0)
if not cam.isOpened():
    print('Cannot open camera')
    exit()


while True:
    ret, frame = cam.read()
    
    if not ret:
        print('cannot receive frame, exiting')
        break
    cv.imshow('frame',frame)
    if cv.waitKey(1) == ord('q'):
        break

cv.destroyAllWindows()
