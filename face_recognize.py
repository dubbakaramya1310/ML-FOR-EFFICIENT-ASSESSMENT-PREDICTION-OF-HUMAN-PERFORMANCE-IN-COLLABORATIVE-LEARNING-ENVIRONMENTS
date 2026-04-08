# facerec.py
import cv2, sys, numpy, os
import time
size = 4
capture_duration = 10
haar_file = 'haarcascade_frontalface_default.xml'
datasets = 'database'
# Part 1: Create fisherRecognizer
print('Training...')
# Create a list of images and a list of corresponding names
(images, lables, names, id) = ([], [], {}, 0)
for (subdirs, dirs, files) in os.walk(datasets):
    for subdir in dirs:
        names[id] = subdir
        subjectpath = os.path.join(datasets, subdir)
        for filename in os.listdir(subjectpath):
            path = subjectpath + '\\' + filename
            #print("Path = ",path)
            lable = id
            images.append(cv2.imread(path, 0))
            lables.append(int(lable))
        id += 1
(width, height) = (130, 100)
# Create a Numpy array from the two lists above
(images, lables) = [numpy.array(lis) for lis in [images, lables]]
# OpenCV trains a model from the images
# NOTE FOR OpenCV2: remove '.face'
#model = cv2.createFisherFaceRecognizer()
def faceDetectStatus():
    try:
        # Create the recognizer
        model = cv2.face.LBPHFaceRecognizer_create()
        model.train(images, lables)
    except Exception as e:
        print("Failed to create or train model:", str(e))
        return ['Error: Model initialization failed']

    face_cascade = cv2.CascadeClassifier(haar_file)
    webcam = cv2.VideoCapture(0)
    start_time = time.time()
    rslt = []

    while (int(time.time() - start_time) < capture_duration):
        ret, im = webcam.read()
        if not ret:
            print("Failed to capture frame from webcam.")
            break

        gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            cv2.rectangle(im, (x, y), (x + w, y + h), (255, 0, 0), 2)
            face = gray[y:y + h, x:x + w]
            face_resize = cv2.resize(face, (width, height))

            try:
                prediction = model.predict(face_resize)
                print('Prediction:', prediction)
                if prediction[1] > 90:
                    rslt.append('True')
                    cv2.putText(im, '%s - %.0f' % (names[prediction[0]], prediction[1]), (x - 10, y - 10),
                                cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 0))
                else:
                    rslt.append('False')
                    cv2.putText(im, 'Not recognized', (x - 10, y - 10), cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 0))
            except Exception as e:
                print("Prediction error:", str(e))
                rslt.append('Error: Prediction failed')

            break  # Only handle one face for this frame

        cv2.imshow('OpenCV', im)
        if cv2.waitKey(10) == 27:  # ESC key to break
            break

    webcam.release()
    cv2.destroyAllWindows()
    return rslt
