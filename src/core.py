from fer.fer import FER
import cv2
import time
import keyboard

possibleEmotions = ['happy', 'sad', 'neutral', 'surprise', 'angry', 'fearful', 'disgust']

class Core():
    def __init__(self, input_module, output_module, renderer=None, renderImg = True, sendImgPath = False, debug=False):
        self.input_module = input_module
        self.renderer = renderer
        self.output_module = output_module
        self.debug = debug
        self.detector = FER()
        self.renderImg = renderImg
        self.sendImgPath = sendImgPath

        if self.debug:
            self.inputTimeSum = 0
            self.detectTimeSum = 0
            self.detectN = 0
            self.renderTimeSum = 0
            self.outputTimeSum = 0
            self.renderN = 0

        if debug:
            print('Core.__init__: detector loaded!')

    def oneLoop(self):
        if self.debug:
            inputStartTime = time.time()
        frame = self.input_module.getFrame()
        if self.debug:
            self.inputTimeSum += time.time() - inputStartTime

        output_code = 0
        if frame is None:
            return 0
        if frame.size == 0:
            return 0
        if self.debug:
            cv2.imshow('input image', frame)
            cv2.waitKey(1)

        if self.debug:
            detectStartTime = time.time()
        results = self.detector.detect_emotions(frame)
        if self.debug:
            self.detectTimeSum += time.time() - detectStartTime
            self.detectN += 1

        if len(results) > 0:
            emotions = results[0]['emotions']
            maxEmotion = max(emotions, key=emotions.get)

            '''
            if self.debug:
                print('DEBUG: Emotion Values: ', emotions)
                print('DEBUG: Max Emotion: ', maxEmotion)
            '''

            if self.renderImg: # Render the avatar images (ex: Window mode or web Module)
                if self.debug:
                    renderStartTime = time.time()
                resultImg = self.renderer.renderEmotionImg(maxEmotion)
                if self.debug:
                    self.renderTimeSum += time.time() - renderStartTime
                    self.renderN += 1
                    outputStartTime = time.time()
                output_code = self.output_module.outputImg(resultImg)
                if self.debug:
                    self.outputTimeSum += time.time() - outputStartTime
            elif self.sendImgPath: # Send the file path to the avatar image (ex: OBS ImageSource Output)
                if self.debug:
                    renderStartTime = time.time()
                imgPath = self.renderer.getEmotionImagePath(maxEmotion)
                if self.debug:
                    self.renderTimeSum += time.time() - renderStartTime
                    self.renderN += 1
                if imgPath is not None:
                    output_code = self.output_module.outputImgPath(imgPath)
                if self.debug:
                    self.outputTimeSum += time.time() - outputStartTime
            else: # Press Hotkey instead of Rendering Image (ex: Hotkey Output)
                output_code = self.output_module.outputHotkey(maxEmotion)
            if output_code == 1: # User hit the halt key
                return 1;
        return 0

    def run(self):
        status = 0
        if self.debug == True:
            frameN = 0
            prevTime = time.time()
        while status==0:
            status = self.oneLoop()
            if self.debug == True:
                frameN += 1
                if time.time() - prevTime > 1: # When one second passed
                    print('DEBUG: fps = ', frameN)
                    if self.detectN > 0:
                        print('DEBUG: Avg Input {}    Avg Detect {}'.format(self.inputTimeSum/self.detectN, self.inputTimeSum/self.detectN))
                    if self.renderN > 0:
                        print('DEBUG: Avg Render {}    Avg Output {}'.format(self.renderTimeSum/self.renderN, self.outputTimeSum/self.renderN))

                    prevTime = time.time()
                    frameN = 0

                    self.inputTimeSum = 0
                    self.detectTimeSum = 0
                    self.detectN = 0
                    self.renderTimeSum = 0
                    self.outputTimeSum = 0
                    self.renderN = 0

                    
        self.input_module.close()

